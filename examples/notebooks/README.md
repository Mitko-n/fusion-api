# Notebook Examples

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Interactive Jupyter notebooks demonstrating **`fusion-api`** declarative REST and GraphQL workflows.

**Beta 0.9.5 status:** These notebooks are provided as-is and use the declarative `StrEnum` + generic HTTP operations API (`FusionClient` and `AsyncFusionClient`).

---

## 📚 Notebook API Patterns

| Pattern | Typical Notebook Use |
|---|---|
| `client.get(Common.ALERTS, params=...)` | Alert exploration and triage |
| `client.get(Endpoint.ENDPOINTS, params=...)` | Endpoint inventory review |
| `client.post(XdrQuery.RUNS, data=...)` | XDR Data Lake threat hunting |
| `client.post(LiveDiscover.RUNS, data=...)` | Real-time endpoint osquery execution |
| `client.post(GraphQL.TAEGIS, data={"query": ..., "variables": ...})` | Taegis GraphQL queries & mutations |
| `poll_transaction` / `upload_file` / `download_file` | Firewall config import/export & MDR polling |
| `client.select_tenant(tenant_id, api_host)` | Multi-tenant partner/organization workflows |
| `process_all_tenants(...)` | Safe concurrent `LIST -> ACT_ON` orchestration across tenants (`fusion_api.multitenant`) |

---

## 📁 Collections

- [`exception_handling.ipynb`](exception_handling.ipynb) — Exception hierarchy, typed errors, and retry handling
- [`event_hooks_audit.ipynb`](event_hooks_audit.ipynb) — Safe sync & async `event_hooks=` audit logging and latency timing (offline mock + live read-only)
- [**Multi-Tenant Orchestration**](multitenant/README.md) — Concurrent cross-tenant workflows (`multitenant_orchestration.ipynb`), reusable starter template (`multitenant_template.ipynb`), and Mermaid execution guides
- [**Fusion Management**](fusion_management/README.md) — Alerts, endpoints, cases, DNS protection, web control, Live Discover, XDR queries, and tenant automation
- [**Firewall Management**](firewall_management/README.md) — Firewall config export/import, firmware upgrades, and MDR Threat Feed operations
- [**GraphQL Examples**](graphql/README.md) — Cases, detections, events, Identity (ITDR), Live Endpoint Search, and threat timeline lineage

---

## 🚀 Execution Notes

1. Configure credentials in `.credentials/config.ini` and install `pip install -e ".[examples]"`.
2. In Jupyter notebooks, call `await` directly at top level for `AsyncFusionClient` instead of `asyncio.run(...)`.
3. Run read-only notebooks first, and test write/delete operations in a non-production tenant.
