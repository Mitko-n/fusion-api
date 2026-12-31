# Fusion API - Getting Started

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Get up and running with **`fusion-api`** — the declarative sync & async Python SDK for Sophos Fusion REST and GraphQL APIs.

---

## 📦 Installation

Requires Python 3.12 or newer:

```bash
pip install fusion-api
```

Or install in editable mode from the repository:

```bash
pip install -e .
```

---

## 🚀 Quick Start (Synchronous)

```python
from fusion_api import FusionClient, Endpoint

with FusionClient(config_path="path/to/config.ini", profile="tenant") as client:
    endpoints = client.get(Endpoint.ENDPOINTS, params={"pageSize": 50})
    print(f"Total endpoints retrieved: {len(endpoints['items'])}")
```

---

## 🧭 Detailed Onboarding Guides

The Getting Started suite is organized into focused guides under [`getting_started/`](./getting_started/README.md):

| Guide | Topic |
|---|---|
| **[Getting Started Hub](./getting_started/README.md)** | Full onboarding path and prerequisites |
| **[Authentication & Profiles](./getting_started/authentication.md)** | OAuth2 credentials, `config.ini`, tenant/partner/org profiles |
| **[Synchronous Client](./getting_started/sync.md)** | Core CRUD (`get`, `post`, `patch`, `put`, `delete`) with `FusionClient` |
| **[Asynchronous Client](./getting_started/async.md)** | Concurrent requests with `AsyncFusionClient` and `asyncio` |
| **[Multi-Tenant Operations](./getting_started/multitenant.md)** | Partner/organization tenant traversal and `select_tenant()` |
| **[GraphQL Data Lake](./getting_started/graphql.md)** | Querying events, detections, cases, and timelines |
| **[Utilities & Helpers](./getting_started/utils.md)** | Formatting, pretty printing, and CSV helpers |

---

## 📚 Next Steps

- **[Docs Hub](./README.md)**: Full documentation index
- **[API Reference](./api_reference.md)**: `FusionClient`, `AsyncFusionClient`, transfers, polling, and exceptions
- **[Endpoints Reference](./endpoints_reference.md)**: Complete REST `StrEnum` catalog
