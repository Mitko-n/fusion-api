# Multi-Tenant Firewall & Alert Orchestration Guide

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Complete walkthrough and concurrency architecture guide for [`multitenant_orchestration.ipynb`](./multitenant_orchestration.ipynb), built on [`fusion_api.multitenant`](../../../src/fusion_api/multitenant.py) and `AsyncFusionClient`.

---

## 1. Prerequisites & Input Files

| Requirement | Purpose | Live (Sections 1–5) | Offline Demo (Section 6) |
|---|---|---|---|
| Root `.credentials/config.ini` (`[partner]` profile) | Partner or Organization OAuth2 credentials | Required | Not required |
| Root `.credentials/mss_fw_tenants.csv` | Target tenants (`name,showAs,id,apiHost`) | Required *(falls back to [`.credentials/tenants.csv.example`](../../../.credentials/tenants.csv.example))* | Not required |
| `pip install -e ".[examples]"` | Installs `fusion-api`, `httpx`, `httpx-retries`, and `utils-api` | Required | Required |

> [!NOTE]
> `load_tenants()` automatically trims whitespace, validates `id` / `name` / `apiHost`, rejects insecure `http://` URLs, and normalizes `apiHost` to `https://...` — you do not need to call `normalize_api_host()` separately when reading a CSV or using Partner/Organization tenant discovery responses.

---

## 2. Two-Level Async Concurrency Architecture

`process_all_tenants()` coordinates concurrent execution at **two independent levels** over a single shared `AsyncFusionClient` connection pool and OAuth token:

1. **Tenant level (`max_concurrent_tenants`)**: An outer `asyncio.TaskGroup` spawns one `process_tenant()` task per tenant, gated by `tenant_semaphore`. Each task enters `async with client.select_tenant(tenant["id"], tenant["apiHost"]):`, which stores `tenant_id` and `api_host` in per-task `contextvars.ContextVar` instances so sibling tasks never overwrite one another's `X-Tenant-ID` header or regional host.
2. **Action level (`max_concurrent_act_on`)**: Inside each tenant task, once `list_resources()` finishes, `apply_actions_to_resources()` spawns a nested `asyncio.TaskGroup` — one `apply_action_to_resource()` task per returned resource — gated by a **global** `action_semaphore` shared across all active tenants.

```mermaid
flowchart TD
    Start["process_all_tenants(client, tenants)"] --> Sem["Init tenant_semaphore & global action_semaphore"]
    Sem --> OuterTG["Outer asyncio.TaskGroup (1 task per tenant)"]

    OuterTG --> T1["Task: Tenant Alpha (acquire tenant_semaphore, select_tenant ContextVar)"]
    OuterTG --> T2["Task: Tenant Beta (acquire tenant_semaphore, select_tenant ContextVar)"]
    OuterTG --> T3["Task: Tenant Gamma (acquire tenant_semaphore, select_tenant ContextVar)"]

    T1 --> L1["await list_resources() -> GET /common/v1/alerts"]
    T2 --> L2["await list_resources() -> GET /common/v1/alerts"]
    T3 --> L3["await list_resources() -> HTTP 403 (isolated failure)"]

    L1 --> InnerTG1["Inner asyncio.TaskGroup (Alpha firewall alerts)"]
    L2 --> InnerTG2["Inner asyncio.TaskGroup (Beta firewall alerts)"]

    InnerTG1 --> A1["alert-a1: acquire action_semaphore -> POST .../actions"]
    InnerTG1 --> A2["alert-a2: acquire action_semaphore -> POST .../actions"]

    InnerTG2 --> B1["alert-b1: acquire action_semaphore -> POST .../actions"]
    InnerTG2 --> B2["missing id: rejected by resource_id() -> invalid_resource"]
    InnerTG2 --> B3["alert-b3: acquire action_semaphore -> HTTP 500 (isolated failed)"]

    A1 --> R1["build_tenant_result(Alpha -> status: succeeded)"]
    A2 --> R1
    B1 --> R2["build_tenant_result(Beta -> status: partially_succeeded)"]
    B2 --> R2
    B3 --> R2
    L3 --> R3["build_tenant_result(Gamma -> status: failed)"]

    R1 --> Out["Return ordered results list"]
    R2 --> Out
    R3 --> Out
```

---

## 3. Notebook Execution Walkthrough (Sections 1–6)

| Notebook Section | What It Runs | Output / Effect |
|---|---|---|
| **Setup** | Imports `AsyncFusionClient`, `Common`, `Firewall`, `load_tenants`, `process_all_tenants`, `print_results`, and `utils_api` helpers; locates root `.credentials/config.ini`. | Gracefully sets `config_path = None` if INI is missing so Section 6 still runs offline. |
| **1. Load Tenants CSV** | Resolves root `.credentials/mss_fw_tenants.csv` via `find_credentials_file("mss_fw_tenants.csv")` (fallback `.credentials/tenants.csv.example`) and loads with `load_tenants()`. | Produces validated `target_tenants` (`name`, `showAs`, `id`, `apiHost`). |
| **2. List Firewalls** | Runs `process_all_tenants(..., list_resources=list_firewalls, act_on_resource=None)` calling `GET /firewall/v1/firewalls`. | Read-only firewall inventory table and sample hostnames/models/firmware. |
| **3. List Firewall Alerts** | Runs `process_all_tenants(..., list_resources=list_firewall_alerts, act_on_resource=None)` calling `GET /common/v1/alerts?product=firewall`. | Read-only summary of alerts filtered exclusively to `product == "firewall"`. |
| **4. Act on Firewall Alerts** | Filters `list_firewall_alerts()` on `allowedActions`, verifies `product == "firewall"`, and posts `POST /common/v1/alerts/{id}/actions` via `process_all_tenants()`. | Executes live actions on eligible firewall alerts (`title="FIREWALL ALERTS (LIST & ACT)"`). |
| **5. Failure Inspection** | Defines `summarize_failures(results)` to extract tenant-level orchestration errors and per-item action failures (`status_code`, `request_id`, `outcome`). | Normalized troubleshooting report. |
| **6. Offline Async Simulation** | Uses a cell-local `async def mock_fusion_handler` (`httpx.MockTransport`) with `SIMULATED_IO_DELAY = 0.25` across 3 mock tenants (`Tenant Alpha`, `Tenant Beta`, `Tenant Gamma`). | Proves async overlap (`~0.80s` for 10 API calls vs `~2.50s` sequential, `peak in-flight = 4`) and error isolation (`succeeded`, `partially_succeeded`, `failed`). |

---

## 4. Network Execution Sequence (Firewall Inventory → Firewall Alerts → Actions)

In the notebook, **firewall inventory** (`mock_fw_results = await process_all_tenants(...)`) completes first, followed by the **firewall-alert list & act** pass (`mock_alert_results = await process_all_tenants(...)`). Inside each pass, all tenants and all eligible alert actions overlap concurrently over HTTPS:

```mermaid
sequenceDiagram
    autonumber
    participant NB as Notebook Runner
    participant Auth as OAuth2 / whoami
    participant Alpha as Tenant Alpha Task
    participant Beta as Tenant Beta Task
    participant Gamma as Tenant Gamma Task
    participant API as Sophos Regional Hosts (0.25s I/O)

    NB->>Auth: Authenticate once (AsyncFusionClient)

    Note over NB,API: Pass 1 - Concurrent Firewall Inventory (Firewall.FIREWALLS)
    par Tenants 1..N overlap in parallel
        Alpha->>API: GET /firewall/v1/firewalls (X-Tenant-ID: alpha)
        Beta->>API: GET /firewall/v1/firewalls (X-Tenant-ID: beta)
        Gamma->>API: GET /firewall/v1/firewalls (X-Tenant-ID: gamma)
        API-->>Alpha: 200 OK (2 firewalls)
        API-->>Beta: 200 OK (1 firewall)
        API-->>Gamma: 403 Forbidden (status="failed", isolated)
    end

    Note over NB,API: Pass 2 - Concurrent Firewall-Only Alerts + Actions
    par Concurrent LIST (product=firewall)
        Alpha->>API: GET /common/v1/alerts?product=firewall
        Beta->>API: GET /common/v1/alerts?product=firewall
        Gamma->>API: GET /common/v1/alerts?product=firewall
        API-->>Gamma: 403 Forbidden (status="failed", isolated)
        API-->>Alpha: 200 OK (2 actionable fw, 1 endpoint ignored, 1 clear skipped)
        API-->>Beta: 200 OK (3 actionable fw alerts)
    end

    par Concurrent ACT_ON bounded by global max_concurrent_act_on
        Alpha->>API: POST /common/v1/alerts/fw-alert-a1/actions
        Alpha->>API: POST /common/v1/alerts/fw-alert-a2/actions
        Beta->>API: POST /common/v1/alerts/fw-alert-b1/actions
        Beta->>API: POST /common/v1/alerts/fw-alert-b3-boom/actions
        API-->>Alpha: 201 Created (succeeded)
        API-->>Alpha: 201 Created (succeeded)
        API-->>Beta: 201 Created (succeeded)
        API-->>Beta: 500 Internal Server Error (partially_succeeded)
    end

    NB->>NB: print_results() + summarize_failures()
```

---

## 5. Safety Filters & Error Isolation Pipeline

Three layered checks guarantee that only valid, firewall-product alerts are mutated and that one failure never aborts sibling items or tenants:

```mermaid
flowchart LR
    Raw["Raw GET /common/v1/alerts (product=firewall)"] --> ProdCheck["Client filter: product == 'firewall'"]
    ProdCheck --> AllowedCheck["Action filter: TARGET_ACTION in allowedActions"]
    AllowedCheck --> IdCheck["resource_id(alert): id or resourceId present?"]
    IdCheck -- Missing --> InvalidRes["outcome: invalid_resource (skipped before HTTP POST)"]
    IdCheck -- Present --> PostAction["Guard product == 'firewall' -> POST /common/v1/alerts/{id}/actions"]
    PostAction -- 2xx --> ItemOK["outcome: succeeded"]
    PostAction -- "4xx / 5xx / Error" --> ItemFail["outcome: failed (tenant status: partially_succeeded)"]
```

---

## 6. What Runs Concurrently vs Sequentially

| Operation | Execution Behavior | Explanation |
|---|---|---|
| Multiple tenants in one `process_all_tenants()` call | **Concurrent** | Outer `asyncio.TaskGroup` runs up to `max_concurrent_tenants` tasks in parallel. |
| Multiple alert actions across all tenants | **Concurrent** | Inner `asyncio.TaskGroup` shares a global `action_semaphore` (`max_concurrent_act_on`) across all tenants. |
| `list_resources()` → `apply_actions_to_resources()` within *one* tenant | **Sequential per tenant** | A tenant must receive its alert IDs before dispatching `POST .../actions`, while other tenants run concurrently. |
| Multi-page `client.get()` within *one* tenant | **Sequential per tenant** | Numbered or cursor (`nextKey`) follow-up pages depend on the previous page's pagination metadata. |
| Pass 1 (firewalls) vs Pass 2 (alerts) in the notebook | **Sequential between passes** | Awaited sequentially (`await process_all_tenants(...)` twice) for clear reporting; can be combined via `asyncio.gather()` if needed. |

---

## 7. Returned Result Structure

Each dictionary in the list returned by `process_all_tenants()` has a consistent schema:

| Key | Type | Values / Meaning |
|---|---|---|
| `status` | `str` | `"succeeded"` (all OK), `"partially_succeeded"` (`LIST` OK, >= 1 action failed), or `"failed"` (`LIST`/tenant context failed) |
| `success` | `bool` | `orchestration_success and all_actions_succeeded` |
| `tenant` | `dict[str, str]` | Tenant record (`name`, `showAs`, `id`, `apiHost`) |
| `statistics` | `dict[str, int]` | `resource_count`, `act_on_count`, `executed_act_on_count`, `act_on_success_count`, `act_on_failure_count` |
| `items` | `list[dict]` | Resources returned by `list_resources()` |
| `act_on_results` | `list[dict]` | Per-resource outcomes (`outcome` is `"succeeded"`, `"failed"`, or `"invalid_resource"`, with `status_code`, `request_id`, `error`) |
