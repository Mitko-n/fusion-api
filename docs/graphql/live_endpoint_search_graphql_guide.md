# Live Endpoint Search GraphQL Guide

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Execute **Live Endpoint Search** and **Live Discover** GraphQL queries and mutations via `client.post(GraphQL.TAEGIS, data={...})` (`https://api.taegis.sophos.com/graphql`).

---

## 1. Available GraphQL Operations (`live-endpoint-search-v1.graphql`)

### Queries
| Query | Arguments | Return Type |
| :--- | :--- | :--- |
| `liveDiscoverEndpointSearch` | `input: EndpointSessionsFilter!` | `LiveDiscoverEndpointsPaged!` |
| `liveDiscoverCategories` | — | `LiveDiscoverCategories!` |
| `liveDiscoverQueries` | `params: LiveDiscoverQueryParams` | `LiveDiscoverQueryPage!` |
| `liveDiscoverQuery` | `id: ID!` | `LiveDiscoverQueryResponse!` |
| `liveDiscoverQueryRuns` | `params: LiveDiscoverQueryRunParams` | `LiveDiscoverExecutionPage!` |
| `liveDiscoverQueryRun` | `runId: ID!`, `params: LiveDiscoverQueryRunByIdParams` | `LiveDiscoverExecutionSummaryResponse!` |
| `liveDiscoverQueryRunEndpoints` | `runId: ID!`, `params: LiveDiscoverEndpointParams` | `LiveDiscoverEndpointExecutionPage!` |
| `liveDiscoverQueryRunResults` | `runId: ID!`, `params: LiveDiscoverQueryRunResultsParams` | `LiveDiscoverExecutionResultsPaged!` |
| `liveDiscoverQueryRunResultsCsv` | `runId: ID!`, `params: liveDiscoverQueryRunResultsCsvRequestParams` | `liveDiscoverQueryRunResultsCsvResponse!` |

### Mutations
- `createLiveDiscoverQuery`, `updateLiveDiscoverQuery`, `deleteLiveDiscoverQuery`
- `runLiveDiscoverQuery`, `cancelLiveDiscoverQueryRun`
- `createLiveDiscoverSession`, `endpointSessions`
- `createLiveDiscoverCatalogCategory`, `updateLiveDiscoverCatalogCategory`, `deleteLiveDiscoverCatalogCategory`

---

## 2. Practical Use Cases

### Use Case 1: Searching Endpoints (`FusionClient.post` + `GraphQL.TAEGIS`)

```python
from fusion_api import FusionClient, GraphQL

query = """
query LiveDiscoverEndpointSearch($input: EndpointSessionsFilter!) {
    liveDiscoverEndpointSearch(input: $input) {
        items {
            id
            hostname
            type
            os { platform name }
            lastSeenAt
        }
        pages {
            fromKey
            nextKey
            size
            maxSize
        }
    }
}
"""

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    result = client.post(
        GraphQL.TAEGIS,
        data={"query": query, "variables": {"input": {"pageSize": 25}}},
    )
    data = result.get("data", {}).get("liveDiscoverEndpointSearch", {})
    endpoints = data.get("items", [])
    print(f"Found {len(endpoints)} endpoints.")
```

---

### Use Case 2: Asynchronous GraphQL Search (`AsyncFusionClient.post` + `GraphQL.TAEGIS`)

```python
import asyncio
from fusion_api import AsyncFusionClient, GraphQL

query = """
query LiveDiscoverEndpointSearch($input: EndpointSessionsFilter!) {
    liveDiscoverEndpointSearch(input: $input) {
        items { id hostname type lastSeenAt }
        pages { nextKey size }
    }
}
"""


async def search_active_endpoints() -> None:
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        response = await client.post(
            GraphQL.TAEGIS,
            data={"query": query, "variables": {"input": {"pageSize": 25}}},
        )
        items = response.get("data", {}).get("liveDiscoverEndpointSearch", {}).get("items", [])
        print(f"Endpoints returned: {len(items)}")


asyncio.run(search_active_endpoints())
```
