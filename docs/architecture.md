# Architecture & Design Overview

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

`fusion-api` applies a zero-boilerplate, declarative HTTP architecture to the **Sophos Fusion API** (Sophos REST and GraphQL APIs).

---

## 1. Why Declarative HTTP Over Monolithic Mixins?

In standard SDK design, developers create separate Python methods for every API operation:
- `list_endpoints()`
- `get_endpoint()`
- `update_endpoint_isolation()`
- `get_firewall()`
- `list_firewalls()`
- ... (160+ individual methods)

### The Problems with Monolithic Mixins
1. **Massive Boilerplate**: 95% of each function is repetitive URL construction, query parameter passing, and HTTP verb calling.
2. **Sync & Async Duplication**: Every new method must be written, documented, and tested twice (`def` vs `async def`).
3. **Specification Drift**: When Sophos adds a new endpoint, the SDK cannot use it until a developer manually adds a new method to the codebase.

---

## 2. High-Level Component Architecture

`fusion-api` separates **Endpoint Declarations** (`StrEnum`) from **HTTP Execution** (`get`, `post`, `patch`, `put`, `delete`):

```mermaid
flowchart TD
    Caller["User Code / Notebooks / fusion_api.multitenant"]
    Endpoints["Domain StrEnum Classes (src/fusion_api/endpoints.py)<br/>Endpoint, Firewall, Common, Tenancy, Mobile, Switch, WiFi, ..."]
    Verbs["HTTP Method Interface<br/>get(), post(), patch(), put(), delete(), request()"]
    SyncClient["FusionClient (Synchronous)<br/>httpx.Client"]
    AsyncClient["AsyncFusionClient (Asynchronous)<br/>httpx.AsyncClient + ContextVar + _auth_lock"]
    PathCtx["Path & Context Engine<br/>_resolve_path(), _resolve_tenants_endpoint(), _validate_context(), _resolve_url()"]
    Pagination["Auto-Pagination Engine<br/>Numbered (pages.total) & Cursor (pages.nextKey / pageFromKey)"]
    Retry["RetryTransport (httpx-retries)<br/>safe methods only, 5 retries, jittered backoff + Retry-After"]
    SophosAPI["Sophos Fusion APIs<br/>id.sophos.com | api.central.sophos.com | Regional Data Hosts | api.taegis.sophos.com/graphql"]

    Caller --> Endpoints
    Caller --> Verbs
    Endpoints --> Verbs
    Verbs --> SyncClient
    Verbs --> AsyncClient
    SyncClient --> PathCtx
    AsyncClient --> PathCtx
    PathCtx --> Pagination
    Pagination --> Retry
    Retry --> SophosAPI
```

### Key Architectural Pillars

1. **Lightweight `StrEnum` Definitions (`src/fusion_api/endpoints.py`)**:
   Endpoints are defined once as pure Python `StrEnum` members. They carry zero runtime overhead and evaluate directly as path strings.
2. **Real HTTP Verbs Instead of CRUD Abstractions**:
   Both `FusionClient` and `AsyncFusionClient` inherit shared sans-I/O configuration, OAuth/whoami parsing, header construction, request preparation, and response decoding from `_BaseFusionClient`, and expose `get()`, `post()`, `patch()`, `put()`, `delete()`, and `request()` directly (including `client.post(GraphQL.TAEGIS, data=...)` for GraphQL) so callers control exact HTTP semantics.
3. **Unified URL Path Resolution (`_resolve_path`)**:
   Accepts `id: str | Mapping[str, str] | Sequence[str] | None` — automatically substituting single `{id}` placeholders, multi-placeholder paths (e.g., `/common/v1/directory/users/{userId}/groups/{groupId}`), or appending identifiers when no template placeholder is present (raising `ValueError` if required placeholders are omitted).
4. **Smart Auto-Pagination (`get` and `post` with `auto_paginate`)**:
   - `get()` auto-paginates by default (`auto_paginate=True`), supporting both numbered (`pages.total` / uncounted `items` < `size`) and cursor (`pages.nextKey` -> `pageFromKey` with cycle guard) pagination.
   - `post()` supports opt-in pagination (`auto_paginate=True`) for POST search endpoints (e.g., `Common.ALERTS_SEARCH`).
5. **Transport-Level Retries (`httpx-retries`)**:
   Both clients wrap their `httpx` transport in `RetryTransport` (`max_retries=5` by default, `status_forcelist={429, 502, 503, 504}`, safe methods only, `backoff_factor=0.5`, `backoff_jitter=1.0`, `max_backoff_wait=120.0`, and `respect_retry_after_header=True`). Mutating methods and their transport failures are not retried automatically. Callers may inject a custom sync or async transport for tests, proxies, or custom TLS configuration.

---

## 3. Authentication & Scope Routing

During `authenticate()`, the client acquires an OAuth2 token from `id.sophos.com` and inspects `/whoami/v1` to determine whether the credentials belong to a **tenant**, **partner**, or **organization**:

```mermaid
flowchart LR
    Auth["OAuth2 Client Credentials<br/>POST id.sophos.com/api/v2/oauth2/token"] --> WhoAmI["GET api.central.sophos.com/whoami/v1"]
    WhoAmI -->|"idType == tenant"| TenantScope["Tenant Scope<br/>X-Tenant-ID + Regional Host<br/>Tenant endpoints enabled"]
    WhoAmI -->|"idType == partner"| PartnerScope["Partner Scope<br/>X-Partner-ID + Global Host<br/>Tenancy.TENANTS -> /partner/v1/tenants"]
    WhoAmI -->|"idType == organization"| OrgScope["Organization Scope<br/>X-Organization-ID + Global Host<br/>Tenancy.TENANTS -> /organization/v1/tenants"]

    PartnerScope -->|"select_tenant(id, api_host)"| SelectedTenant["Selected Tenant Context<br/>X-Tenant-ID + Tenant Regional Host"]
    OrgScope -->|"select_tenant(id, api_host)"| SelectedTenant
    SelectedTenant -->|"select_owner() or async with exit"| OwnerRestore["Restored Owner Context"]
    PartnerScope -.->|"Regional endpoint without select_tenant()"| Error["TenantNotSelectedError"]
    OrgScope -.->|"Regional endpoint without select_tenant()"| Error
```

- `_resolve_tenants_endpoint()` automatically translates `Tenancy.TENANTS` (`/tenants`) to `/partner/v1/tenants` or `/organization/v1/tenants` based on `idType`, or synthesizes the current tenant summary when authenticated directly as a tenant.
- `_validate_context()` raises `TenantNotSelectedError` (a `FusionApiError` subclass) if a partner or organization client calls a tenant-scoped endpoint before calling `select_tenant(tenant_id, api_host)`.

---

## 4. Task-Isolated Async Multi-Tenant Execution

`AsyncFusionClient` uses `contextvars.ContextVar` (`_tenant_id_var`, `_api_host_var`) and an `asyncio.Lock` (`_auth_lock`) so concurrent tasks can safely share one `httpx.AsyncClient` connection pool and OAuth token:

```mermaid
sequenceDiagram
    participant Caller as Async Caller / process_all_tenants()
    participant Client as AsyncFusionClient (Shared Pool + Token)
    participant TaskA as Task A (ContextVar Copy A)
    participant TaskB as Task B (ContextVar Copy B)
    participant API as Sophos Regional API

    Caller->>Client: async with AsyncFusionClient(...)
    Client->>API: POST /oauth2/token + GET /whoami/v1 (once)

    par Concurrent Tenant Tasks
        Caller->>TaskA: process_tenant(Tenant A)
        TaskA->>Client: async with client.select_tenant(A_id, A_host)
        Note over TaskA: ContextVar A = (A_id, A_host)
        TaskA->>API: GET /common/v1/alerts (X-Tenant-ID: A_id)
        API-->>TaskA: 200 OK (Tenant A alerts)
        TaskA->>Client: __aexit__ resets ContextVar A
    and
        Caller->>TaskB: process_tenant(Tenant B)
        TaskB->>Client: async with client.select_tenant(B_id, B_host)
        Note over TaskB: ContextVar B = (B_id, B_host)
        TaskB->>API: POST /common/v1/alerts/{id}/actions (X-Tenant-ID: B_id)
        Note over API,TaskB: On 429, RetryTransport waits Retry-After & retries
        API-->>TaskB: 201 Created
        TaskB->>Client: __aexit__ resets ContextVar B
    end
```

`select_tenant()` returns `_AsyncTenantContext`, which supports both:
- `async with client.select_tenant(tenant_id, api_host):` for automatic task-isolated cleanup, and
- Imperative `client.select_tenant(tenant_id, api_host)` + `client.select_owner()` for sequential scripts.

For multi-tenant fan-out orchestration (`fusion_api.multitenant`), see [Multi-Tenant Orchestration Architecture](guides/multitenant_architecture.md).
