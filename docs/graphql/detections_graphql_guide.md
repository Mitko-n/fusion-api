# Detections GraphQL Guide (`detections-v2.graphql`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Guide to searching, aggregating, and updating threat detections and alerts via `GraphQL.TAEGIS` using `detections-v2.graphql`.

---

## 1. Schema Overview (`detections-v2.graphql`)

| Operation | Type | Arguments | Description |
| :--- | :--- | :--- | :--- |
| `detectionSearch` | Query | `in: SearchRequestInput` | Search detections using CQL/QL filters |
| `detectionPoll` | Query | `in: PollRequestInput` | Poll asynchronous detection search results by `search_id` |
| `detectionRetrieveById` | Query | `in: GetByIDRequestInput` | Retrieve detections by IDs |
| `detectionRetrieveByHost` | Query | `in: GetByIDRequestInput` | Retrieve detections by host IDs |
| `detectionAggregatesBySeverity` | Query | `in: AggregateAlertsBySeverityInputInput` | Aggregate detection counts by severity |
| `detectionCountByTenant` | Query | `in: AlertsCountByTenantInput!` | Count detections per tenant |
| `detectionUpdateResolutionInfo` | Mutation | `in: UpdateResolutionRequestInput` | Update detection resolution status |
| `detectionUpdateInvestigationInfo` | Mutation | `in: UpdateInvestigationRequestInput` | Update detection investigation metadata |

---

## 2. Synchronous Search (`FusionClient`)

```python
from utils_api import print_data

from fusion_api import FusionClient, GraphQL

QUERY = """
query SearchDetections($in: SearchRequestInput) {
    detectionSearch(in: $in) {
        status
        search_id
        alerts {
            total_results
            list {
                id
                status
                metadata {
                    title
                    severity
                    confidence
                }
            }
        }
    }
}
"""

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    response = client.post(
        GraphQL.TAEGIS,
        data={"query": QUERY, "variables": {"in": {"cql_query": "FROM alert", "limit": 20}}},
    )
    search_data = (response.get("data") or {}).get("detectionSearch") or {}
    detections = (search_data.get("alerts") or {}).get("list") or []
    print(f"Retrieved {len(detections)} detection(s)")
    print_data(detections, output_format="json", numbering=True)
```

---

## 3. Asynchronous Aggregation (`AsyncFusionClient`)

```python
import asyncio

from utils_api import print_data

from fusion_api import AsyncFusionClient, GraphQL

QUERY = """
query DetectionSeverity($in: AggregateAlertsBySeverityInputInput) {
    detectionAggregatesBySeverity(in: $in) {
        total_count
        severities {
            severity
            count
        }
    }
}
"""


async def fetch_severity_aggregates() -> dict:
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        response = await client.post(
            GraphQL.TAEGIS,
            data={"query": QUERY, "variables": {"in": {}}},
        )
        return (response.get("data") or {}).get("detectionAggregatesBySeverity") or {}


aggregates = asyncio.run(fetch_severity_aggregates())
print_data(aggregates, output_format="json")
```

> See [`examples/notebooks/graphql/detections_graphql_api_example.ipynb`](../../examples/notebooks/graphql/detections_graphql_api_example.ipynb) for an interactive sync + async notebook example.
