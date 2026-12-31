# XDR Data Lake Query API Guide (`XdrQuery`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Run scheduled and ad-hoc telemetry queries across the Sophos Fusion XDR Data Lake.

> [!WARNING]
> **Legacy REST API:** Prefer `GraphQL.TAEGIS` (`search-v1.graphql` / `events-v1.graphql`) for new integrations. See the [Events GraphQL Guide](../graphql/events_graphql_guide.md) and [GraphQL API Reference](../graphql_reference.md).

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Query Runs** | `XdrQuery.RUNS` | `/xdr-query/v1/queries/runs` | `get()`, `post()` |
| **Run Status** | `XdrQuery.RUN_STATUS` | `/xdr-query/v1/queries/runs/{id}` | `get(id=...)` |
| **Run Results** | `XdrQuery.RUN_RESULTS` | `/xdr-query/v1/queries/runs/{id}/results` | `get(id=...)` |

---

## 2. Usage Examples

```python
from fusion_api import FusionClient, XdrQuery

SQL = "SELECT hostname, os_name FROM endpoints WHERE health_status = 'bad'"

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # 1. Check recent runs
    runs = client.get(XdrQuery.RUNS, params={"pageSize": 5})
    for r in runs.get("items", []):
        print(f"Run {r['id']}: status={r.get('status')}")

    # 2. Submit ad-hoc XDR query
    run = client.post(XdrQuery.RUNS, data={"query": SQL})
    print(f"Submitted run ID: {run.get('id')}")
```
