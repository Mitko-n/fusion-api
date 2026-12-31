# Events GraphQL Guide (`events-v1.graphql`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Guide to querying Sophos Taegis / XDR security telemetry events via `GraphQL.TAEGIS` using the schema defined in `events-v1.graphql`.

---

## 1. Schema Overview (`events-v1.graphql`)

`events-v1.graphql` exposes the `events` query for retrieving normalized sensor telemetry `Event` records by their resource names (`rns`):

- **Query**: `events(input: EventsInput!): [Event]!`
- **Input (`EventsInput`)**:
  - `rns: [ResourceName!]!` — List of event resource names (`rn`) to retrieve.
- **Key `Event` Fields**:
  - `rn` (`ResourceName!`): Unique resource name for the event.
  - `eventType` (`EventType!`): Event category (`PROCESS`, `NETFLOW`, `DNS_QUERY`, `AUTH`, `FILE_MOD`, `DETECTION_FINDING`, etc.).
  - `summary` (`String!`): Standardized human-readable event description.
  - `eventTime` (`Time!`) / `ingestTime` (`Time!`): Sensor event timestamp and platform ingest timestamp.
  - `values` (`Map!`): Normalized JSON object containing event attributes.
  - `additionalData` (`EventAdditionalData`): Optional extra context (`originalData`, `mitreAttackTechniques { id }`, `detections { id }`).

---

## 2. Synchronous Query (`FusionClient`)

```python
from utils_api import print_data

from fusion_api import FusionClient, GraphQL

QUERY = """
query GetEvents($input: EventsInput!) {
    events(input: $input) {
        rn
        eventType
        summary
        eventTime
        ingestTime
        values
        additionalData {
            mitreAttackTechniques { id }
            detections { id }
        }
    }
}
"""

event_rns = ["rn:taegis:...:event:..."]

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    response = client.post(
        GraphQL.TAEGIS,
        data={"query": QUERY, "variables": {"input": {"rns": event_rns}}},
    )
    events = [ev for ev in ((response.get("data") or {}).get("events") or []) if ev]
    print(f"Retrieved {len(events)} event(s)")
    print_data(events, output_format="json", numbering=True)
```

---

## 3. Asynchronous Query (`AsyncFusionClient`)

```python
import asyncio

from utils_api import print_data

from fusion_api import AsyncFusionClient, GraphQL

QUERY = """
query GetEvents($input: EventsInput!) {
    events(input: $input) {
        rn
        eventType
        summary
        eventTime
        values
    }
}
"""


async def fetch_events(rns: list[str]) -> list[dict]:
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        response = await client.post(
            GraphQL.TAEGIS,
            data={"query": QUERY, "variables": {"input": {"rns": rns}}},
        )
        return [ev for ev in ((response.get("data") or {}).get("events") or []) if ev]


events = asyncio.run(fetch_events(["rn:taegis:...:event:..."]))
print_data(events, output_format="json", numbering=True)
```

> See [`examples/notebooks/graphql/events_graphql_api_example.ipynb`](../../examples/notebooks/graphql/events_graphql_api_example.ipynb) for an interactive sync + async notebook example.
