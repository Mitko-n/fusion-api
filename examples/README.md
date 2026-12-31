# Examples Catalog (`fusion-api`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A curated collection of production-grade, zero-boilerplate examples demonstrating the **Sophos Fusion CRUD SDK**.

All examples use declarative domain `StrEnum` endpoints with generic `get()`, `post()`, `patch()`, and `delete()` operations.

---

## 📁 Catalog Layout

```text
examples/
├── scripts/                  # Runnable Python Example Scripts
│   ├── README.md             # Scripts index and quick run guide
│   ├── quickstart.py         # Top-level dual sync/async quickstart demonstration
│   │
│   ├── sync/                 # Synchronous Client Examples (FusionClient)
│   │   ├── basic_usage.py
│   │   ├── advanced_scenarios.py
│   │   ├── bulk_tag_endpoints_from_csv.py
│   │   ├── dns_protection_example.py
│   │   ├── exception_handling_example.py
│   │   ├── firewall_operations.py
│   │   ├── live_discover_queries.py
│   │   ├── multi_tenant.py
│   │   ├── xdr_queries.py
│   │   ├── test_installation.py
│   │   └── README.md
│   │
│   ├── async/                # Asynchronous Client Examples (AsyncFusionClient)
│   │   ├── basic_usage_async.py
│   │   ├── advanced_scenarios_async.py
│   │   ├── bulk_tag_endpoints_from_csv_async.py
│   │   ├── dns_protection_example_async.py
│   │   ├── exception_handling_example_async.py
│   │   ├── firewall_operations_async.py
│   │   ├── live_discover_queries_async.py
│   │   ├── multi_tenant_async.py
│   │   ├── tenant_context_management_async.py
│   │   ├── xdr_queries_async.py
│   │   └── README.md
│   │
│   └── multitenant/          # Cross-Tenant Batch Orchestration (fusion_api.multitenant)
│       ├── async_alarms_workflow.py # Step-by-step concurrent list & act alarms workflow
│       ├── list_only.py             # Concurrent read-only alert inspection across tenants
│       └── list_act_on_live.py      # Concurrent alert listing and action execution
│
├── sql_queries/              # Predefined SQL Queries for Live Discover & XDR
│   ├── installed_programs.sql
│   ├── live_scan_summary.sql
│   ├── running_processes_windows_sophos.sql
│   ├── xdr_name_path_hosts.sql
│   └── README.md
│
└── notebooks/                # Jupyter Notebooks
    ├── exception_handling.ipynb
    ├── multitenant/          # Cross-tenant notebooks, starter template & Mermaid guides
    ├── firewall_management/
    ├── fusion_management/
    └── graphql/
```

---

## ⚡ Quick Verification

To verify your installation and connection immediately:

```bash
python examples/scripts/sync/test_installation.py
python examples/scripts/quickstart.py
```
