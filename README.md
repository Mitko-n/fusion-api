# Fusion API - Sophos Fusion HTTP & GraphQL SDK

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A lightweight, declarative, zero-boilerplate Python 3.12+ SDK for **Sophos Fusion APIs** using domain-grouped `StrEnum` classes and generic HTTP operations.

**Beta 0.9.5 API:** Endpoint definitions and documentation are checked against 21 OpenAPI documents and 12 GraphQL schemas from the official [Sophos Fusion API Reference](https://developer.sophos.com/). [Schema compatibility and update guidance](./docs/schema_compatibility.md) explains the known endpoint differences and effects of refreshing schemas. Vendor specification snapshots are excluded from version control and are not automatically refreshed from Sophos.

---

## 🌟 Key Architecture & Features

`fusion_api` replaces 160+ monolithic wrapper methods with clean domain `StrEnum` classes and generic HTTP operations (`get`, `post`, `patch`, `put`, `delete`).

| Feature | Fusion API (`fusion-api`) |
|---|---|
| **Architecture** | **Domain `StrEnum` classes + generic HTTP verbs** |
| **Endpoint Registry** | **22 REST Domain Classes + GraphQL** (`Endpoint.*`, `Firewall.*`, `Common.*`, `GraphQL.TAEGIS`) |
| **Client Modes** | **Dual Native Sync & Async** (`FusionClient` & `AsyncFusionClient`) |
| **Core CRUD & Actions** | **`get`, `post`, `patch`, `put`, `delete`** |
| **Auto-Pagination** | **Transparent numbered (`pages.total`) & cursor (`pages.nextKey`) pagination** |
| **Path Resolution** | **Dynamic template substitution** (`{id}`, `{userId}/{groupId}`) |
| **Async Multi-Tenancy** | **Task-isolated `ContextVar` switching via `select_tenant()`** |
| **Transport Resilience** | **Five retries for safe methods on transient HTTP/network failures; exponential backoff with jitter and `Retry-After` support** |
| **Error Handling** | **Typed exception hierarchy** (`AuthenticationError`, `NotFoundError`, `RateLimitError`, `TenantNotSelectedError`) |

---

## 📦 Installation

```bash
pip install fusion-api
```

Or install in editable mode for local development:

```bash
git clone https://github.com/Mitko-n/fusion-api.git
cd fusion-api
pip install -e .
```

---

## 🚀 Quick Start

### 1. Synchronous Client

```python
from fusion_api import FusionClient, Endpoint

# Initialize client using your INI credentials file
with FusionClient(config_path="path/to/config.ini", profile="tenant") as client:
    # GET collection with automatic pagination
    endpoints = client.get(Endpoint.ENDPOINTS, params={"pageSize": 50})
    print(f"Total endpoints retrieved: {len(endpoints['items'])}")

    # GET single item by ID
    single_endpoint = client.get(Endpoint.ENDPOINTS, id="00000000-0000-0000-0000-000000000101")
    print(f"Hostname: {single_endpoint.get('hostname')}")
```

### 2. Asynchronous Client

```python
import asyncio
from fusion_api import AsyncFusionClient, Endpoint, Firewall


async def main():
    async with AsyncFusionClient(config_path="path/to/config.ini", profile="tenant") as client:
        # Fetch endpoints and firewalls concurrently
        async with asyncio.TaskGroup() as tg:
            ep_task = tg.create_task(client.get(Endpoint.ENDPOINTS, params={"pageSize": 20}))
            fw_task = tg.create_task(client.get(Firewall.FIREWALLS, params={"pageSize": 20}))

        endpoints = ep_task.result()
        firewalls = fw_task.result()
        print(f"Endpoints: {len(endpoints.get('items', []))}")
        print(f"Firewalls: {len(firewalls.get('items', []))}")


asyncio.run(main())
```

---

## 📚 Domain StrEnum Organization

Endpoints are grouped cleanly into REST and GraphQL domain classes:

| Domain Class | Description | Example Endpoints |
|---|---|---|
| `Endpoint` | Endpoints, isolation, tamper protection, policies, groups | `Endpoint.ENDPOINTS`, `Endpoint.ENDPOINT_ISOLATION` |
| `Firewall` | Managed firewalls, groups, backups, firmware versions | `Firewall.FIREWALLS`, `Firewall.FIREWALL_GROUPS` |
| `Common` | Alerts, directory users, user groups, admin roles | `Common.ALERTS`, `Common.DIRECTORY_USERS` |
| `Detections` | Threat detections and investigative telemetry *(Legacy REST — prefer `GraphQL.TAEGIS`)* | `Detections.DETECTIONS`, `Detections.DETECTION_DETAIL` |
| `Cases` | Incident cases and investigation management *(Legacy REST — prefer `GraphQL.TAEGIS`)* | `Cases.CASES`, `Cases.CASE_DETECTIONS` |
| `LiveDiscover` | On-demand live endpoint osquery execution *(Legacy REST — prefer `GraphQL.TAEGIS`)* | `LiveDiscover.QUERIES`, `LiveDiscover.RUNS` |
| `XdrQuery` | Data Lake SQL queries across Sophos XDR *(Legacy REST — prefer `GraphQL.TAEGIS`)* | `XdrQuery.RUNS` |
| `Tenancy` | Partner and Organization tenant management | `Tenancy.PARTNER_TENANTS`, `Tenancy.ORG_TENANTS` |
| `Accounts` | Account management access tokens (global host) | `Accounts.ACCESS_TOKENS`, `Accounts.ACCESS_TOKEN_DETAIL` |
| `Licensing` | Account and firewall licensing (global host) | `Licensing.LICENSES`, `Licensing.FIREWALLS` |
| `CloudSecurity` | Cloud Security runtime detection profiles | `CloudSecurity.PROFILES`, `CloudSecurity.PROFILE_DETAIL` |
| `GraphQL` | Taegis / XDR / AI Defense GraphQL queries & mutations | `GraphQL.TAEGIS` |
| ... and other domains | `Audit`, `DnsProtection`, `AccountHealthCheck`, `Siem`, `WebFiltering`, etc. | See [REST Endpoints Reference](./docs/endpoints_reference.md) |

---

## 📖 Documentation Index

- [**Master Documentation Hub**](./docs/README.md) — Central documentation index for `fusion-api`.
- [**Getting Started Hub**](./docs/getting_started/README.md) — Onboarding guides for sync, async, authentication, and multi-tenancy.
- [**Domain API Guides**](./docs/guides/) — Detailed guides for `Endpoint`, `Firewall`, `Common`, `DnsProtection`, `LiveDiscover`, and more.
- [**GraphQL Suite Guides**](./docs/graphql/README.md) — Security events, detections, cases, and threat timelines.
- [**REST Endpoints Reference**](./docs/endpoints_reference.md) — Complete catalog of REST domain `StrEnum` classes, paths, and query parameters.
- [**GraphQL API Reference**](./docs/graphql_reference.md) — Complete catalog of GraphQL queries and mutations (`GraphQL.TAEGIS`).
- [**Architecture & Design**](./docs/architecture.md) — Declarative HTTP architecture, `ContextVar` tenant isolation, and `httpx-retries`.
- [**Examples**](./examples/README.md) — Over 20 runnable sync, async, multi-tenant, SQL, and notebook examples.

---

## 🧪 Running Tests & Code Quality

```bash
# Run unit tests
pytest tests/ -v

# Lint & format check with Ruff
ruff check .
ruff format --check .

# Type checking
pyright
```

---

## 📄 License & Legal Notice

This project (`src/fusion_api/`, `tests/`, `examples/`, `README.md`, and `docs/`) is licensed under the MIT License — see [LICENSE](./LICENSE) and [NOTICE](./NOTICE) for full details.

- **Third-Party API Specifications**: Third-party Sophos OpenAPI and GraphQL specifications from the [Sophos Fusion API Reference](https://developer.sophos.com/) remain the property of **Sophos Ltd.**, are excluded from this repository, and are not covered by the MIT License.
- **Trademarks & Non-Affiliation**: `fusion-api` is an independent, unofficial client library and is not affiliated with, endorsed by, or supported by Sophos Ltd. *Sophos* and *Sophos Fusion* are trademarks of Sophos Ltd.
