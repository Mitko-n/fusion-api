# Threat Timeline GraphQL Guide (`threat-timeline-v2.graphql`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Guide to process lineage graph traversal and entity threat enrichment via `GraphQL.TAEGIS` using `threat-timeline-v2.graphql`.

---

## 1. Schema Overview (`threat-timeline-v2.graphql`)

| Operation | Type | Arguments | Description |
| :--- | :--- | :--- | :--- |
| `searchLineage` | Query | `input: SearchLineageInput!` | Search process/entity lineage items |
| `processLineageTreeSearch` | Query | `input: LineageProcessInput!` | Traverse process execution lineage tree |
| `lineageNodeTopRelatedEvents` | Query | `input: LineageNodeTopRelatedEventsInput!` | Retrieve top related events for a lineage node |
| `enrichmentJobs` | Query | `tokens: [UUID!]!` | Poll enrichment job status by job tokens |
| `enrichmentQueries` | Query | `queryIds: [UUID!]!` | Retrieve enrichment query entries |
| `enrichNode` | Mutation | `input: EnrichNodeInput!` | Trigger asynchronous enrichment for a lineage node (returns `UUID!`) |

---

## 2. Synchronous Lineage Search (`FusionClient`)

```python
from utils_api import print_data

from fusion_api import FusionClient, GraphQL

QUERY = """
query SearchLineage($input: SearchLineageInput!) {
    searchLineage(input: $input) {
        processCorrelationId
        counts {
            lineageNode
            lineageNodeDetections
            lineageNodeKeyActivities
            lineageNodeChildProcesses
        }
    }
}
"""

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    response = client.post(
        GraphQL.TAEGIS,
        data={
            "query": QUERY,
            "variables": {
                "input": {
                    "lineageId": "your-lineage-id",
                    "processCorrelationIds": ["your-process-correlation-id"],
                }
            },
        },
    )
    items = (response.get("data") or {}).get("searchLineage") or []
    print_data(items, output_format="json", numbering=True)
```

---

## 3. Asynchronous Enrichment & Polling (`AsyncFusionClient`)

```python
import asyncio

from fusion_api import AsyncFusionClient, GraphQL, async_poll_until

ENRICH_MUTATION = """
mutation EnrichNode($input: EnrichNodeInput!) {
    enrichNode(input: $input)
}
"""

JOB_QUERY = """
query EnrichmentJobs($tokens: [UUID!]!) {
    enrichmentJobs(tokens: $tokens) {
        token
        status
    }
}
"""


async def enrich_and_wait(node_id: str) -> dict:
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        start_resp = await client.post(
            GraphQL.TAEGIS,
            data={"query": ENRICH_MUTATION, "variables": {"input": {"nodeId": node_id}}},
        )
        token = start_resp["data"]["enrichNode"]

        return await async_poll_until(
            lambda: client.post(GraphQL.TAEGIS, data={"query": JOB_QUERY, "variables": {"tokens": [token]}}),
            is_done=lambda r: r.get("data", {}).get("enrichmentJobs", [{}])[0].get("status") == "COMPLETED",
            timeout=120.0,
        )


result = asyncio.run(enrich_and_wait("node-id"))
print(result)
```

> See [`examples/notebooks/graphql/threat_timeline_graphql_api_example.ipynb`](../../examples/notebooks/graphql/threat_timeline_graphql_api_example.ipynb) for an interactive sync + async notebook example.
