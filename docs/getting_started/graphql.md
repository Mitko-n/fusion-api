# GraphQL Security Data Lake Guide

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Sophos Fusion GraphQL endpoints provide advanced search and correlation across security events, detections, cases, and threat timelines.

---

## 1. GraphQL Endpoint & Queries

The GraphQL endpoint is declared in `GraphQL.TAEGIS`:

```python
from fusion_api import GraphQL

print(GraphQL.TAEGIS)  # "https://api.taegis.sophos.com/graphql"
```

Execute GraphQL queries via `client.post(GraphQL.TAEGIS, data={"query": ..., "variables": ...})`.

---

## 2. Example: Querying Security Events

```python
from fusion_api import FusionClient, GraphQL

EVENTS_QUERY = """
query GetEvents($first: Int) {
  events(first: $first) {
    edges {
      node {
        id
        timestamp
        type
        severity
      }
    }
  }
}
"""

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    response = client.post(
        GraphQL.TAEGIS,
        data={
            "query": EVENTS_QUERY,
            "variables": {"first": 10},
        },
    )
    print(response.get("data", {}).get("events"))
```

---

## 3. Interactive GraphQL Notebooks

Explore our working Jupyter notebooks in `examples/notebooks/graphql/`:
- `cases_graphql_api_example.ipynb`
- `detections_graphql_api_example.ipynb`
- `events_graphql_api_example.ipynb`
- `live_endpoint_search_graphql_api_example.ipynb`
- `threat_timeline_graphql_api_example.ipynb`
