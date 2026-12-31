# Live Discover API Guide (`LiveDiscover`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Query real-time device telemetry across live endpoints and servers using osquery SQL.

> [!WARNING]
> **Legacy REST API:** Prefer `GraphQL.TAEGIS` (`live-endpoint-search-v1.graphql`) for new integrations. See the [Live Endpoint Search GraphQL Guide](../graphql/live_endpoint_search_graphql_guide.md) and [GraphQL API Reference](../graphql_reference.md).

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Predefined Queries** | `LiveDiscover.QUERIES` | `/live-discover/v1/queries` | `get()` |
| **Query Runs** | `LiveDiscover.RUNS` | `/live-discover/v1/queries/runs` | `get()`, `post()` |
| **Run Status** | `LiveDiscover.RUN_STATUS` | `/live-discover/v1/queries/runs/{id}` | `get(id=...)` |
| **Run Results** | `LiveDiscover.RUN_RESULTS` | `/live-discover/v1/queries/runs/{id}/results` | `get(id=...)` |

---

## 2. Usage Examples

```python
from fusion_api import FusionClient, LiveDiscover

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # 1. Discover available queries
    queries = client.get(LiveDiscover.QUERIES)
    print(f"Predefined queries available: {len(queries.get('items', []))}")

    # 2. Check recent runs
    runs = client.get(LiveDiscover.RUNS, params={"pageSize": 5})
    for run in runs.get("items", []):
        print(f"Run {run['id']} status: {run.get('status')}")
```
