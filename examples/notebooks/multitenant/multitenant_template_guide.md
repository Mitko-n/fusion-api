# Multi-Tenant Orchestration Starter Template Guide

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Documentation and rollout workflow for [`multitenant_template.ipynb`](./multitenant_template.ipynb) — a copy-and-customize starter notebook for building concurrent `fusion_api.multitenant` workflows.

---

## 1. Quick Customization Checklist

Every place you need to edit in [`multitenant_template.ipynb`](./multitenant_template.ipynb) is marked with `# TODO:`:

| Step | Notebook Cell | What to Customize |
|---|---|---|
| **Step 1 — Config** | `tpl-step1-code` | `PROFILE` (`"partner"` / `"organization"`), `USE_TENANTS_CSV`, `TENANTS_CSV_NAME`, semaphore limits (`MAX_CONCURRENT_TENANTS`, `MAX_CONCURRENT_ACT_ON`), and `RESOURCE_NAME`. |
| **Step 2 — Tenant Source** | `tpl-step2-code` | Choose root `.credentials/<TENANTS_CSV_NAME>` (`load_tenants()`) or live Partner/Org discovery (`Tenancy.PARTNER_TENANTS` / `ORGANIZATION_TENANTS`), plus optional tenant filtering. |
| **Step 3 — `list_resources()`** | `tpl-step3-code` | Target endpoint (`Firewall.FIREWALLS`, `Endpoint.ENDPOINTS`, `Common.ALERTS`, `Cases.CASES`), query `params`, and client-side eligibility filtering. |
| **Step 4 — `act_on_resource()`** | `tpl-step4-code` | Target write endpoint (`post`, `patch`, `delete`), payload mapping, and defensive pre-action validation. |

---

## 2. Recommended Safe Rollout Lifecycle

Follow Steps 1–8 in order so every campaign is validated offline and read-only before sending live writes across customer tenants:

```mermaid
flowchart TD
    Copy["Copy multitenant_template.ipynb to task notebook"] --> Config["Step 1: Set profile, limits, and resource label"]
    Config --> Tenants["Step 2: Load CSV or discover tenants"]
    Tenants --> ListCb["Step 3: Implement list_resources() callback"]
    ListCb --> ActCb["Step 4: Implement act_on_resource() callback and guards"]
    ActCb --> Offline["Step 8: Test callbacks offline with MockTransport"]
    Offline --> Preview["Step 5: Run live read-only listing (act_on_resource=None)"]
    Preview --> LiveRun["Step 6: Run LIST -> ACT_ON across tenants"]
    LiveRun --> Audit["Step 7: Run inspect_failures() & export report"]
```

---

## 3. Callback Contract & Data Flow

`process_all_tenants()` isolates tenant credentials with `ContextVar`, runs your callbacks concurrently, and aggregates every outcome automatically:

```mermaid
flowchart LR
    Tenants["target_tenants: list of id/name/apiHost dicts"] --> Orchestrator["process_all_tenants()"]
    Orchestrator --> Select["Per-tenant select_tenant() ContextVar"]
    Select --> ListFn["Step 3: await list_resources(client, **LIST_KWARGS)"]
    ListFn --> Items["list[JSONDict] (filtered resources)"]
    Items --> Gate{"act_on_resource provided?"}
    Gate -- No --> Results["build_tenant_result(list only)"]
    Gate -- Yes --> ValidateId["resource_id(item) check (id or resourceId)"]
    ValidateId --> ActFn["Step 4: await act_on_resource(client, item, **ACT_ON_KWARGS)"]
    ActFn --> Results
    Results --> Output["Step 7: print_results() + inspect_failures()"]
```

---

## 4. Step-by-Step Reference

| Step | Purpose | Key Detail |
|---|---|---|
| **Step 1** | Setup & constants | Locates root `.credentials/config.ini` gracefully so offline Step 8 still works even without live credentials. |
| **Step 2** | Tenant list construction | Supports both curated CSVs (`load_tenants()` normalizes hosts to HTTPS) and live `Tenancy` endpoint discovery. |
| **Step 3** | `list_resources()` | Keep all eligibility filtering inside `list_resources()` so Step 5 listing matches the exact items Step 6 acts on. |
| **Step 4** | `act_on_resource()` | Raise `ValueError` if an item fails domain safety checks; `multitenant` records it as `outcome="failed"` without stopping sibling items or tenants. |
| **Step 5** | Live read-only check | Passes `act_on_resource=None` to verify permissions, API latency, and resource counts safely. |
| **Step 6** | Live execution | Runs `list_resources()` followed by `act_on_resource()` across all target tenants. |
| **Step 7** | Failure audit | `inspect_failures()` surfaces failed tenants (`orchestration_failed`) and failed actions (`invalid_resource` / `failed`) with `status_code` and `request_id`. |
| **Step 8** | Offline harness | Cell-local `import httpx` + `async def` `MockTransport` (`0.15s` simulated delay) verifies callback payloads and concurrency overlap locally. |

---

## 5. Adaptation Recipes

Swap the `# TODO` blocks in **Steps 3 & 4** to target other Sophos Fusion API domains:

| Use Case | Step 3 (`list_resources`) | Step 4 (`act_on_resource`) |
|---|---|---|
| **Firewall Alerts Only** | `Common.ALERTS` with `params={"product": ["firewall"]}` + client filter `product == "firewall"` | `Common.ALERT_ACTIONS` (`{"action": "acknowledge"}`) |
| **Firewall Inventory / Action** | `Firewall.FIREWALLS` (`act_on_resource=None` for inventory) | `Firewall.FIREWALL_ACTION` (`firewallId=resource["id"]`) |
| **Endpoint Tamper / Isolation** | `Endpoint.ENDPOINTS` (optionally filter `os`, `isolation.status`) | `Endpoint.ISOLATION` (`id=resource["id"]`, `{"enabled": True}`) |
| **MDR / XDR Case Updates** | `Cases.CASES` (filter by `status`, `severity`) | `Cases.CASE_DETAIL` (`patch`, `id=resource["id"]`, `{"status": ...}`) |

For a complete pre-built implementation using root `.credentials/mss_fw_tenants.csv`, firewalls, and `firewall`-product alerts, see [`multitenant_orchestration.ipynb`](./multitenant_orchestration.ipynb) and [`multitenant_orchestration_guide.md`](./multitenant_orchestration_guide.md).
