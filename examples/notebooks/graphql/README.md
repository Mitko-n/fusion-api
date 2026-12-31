# GraphQL Notebooks (`fusion_api`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Interactive Jupyter notebooks demonstrating Sophos Fusion XDR / Taegis GraphQL queries and mutations through `GraphQL.TAEGIS` using `FusionClient` and `AsyncFusionClient`.

---

## 📁 Notebooks

- [**`cases_graphql_api_example.ipynb`**](cases_graphql_api_example.ipynb) — List and inspect investigation cases (`cases-v2.graphql`)
- [**`detections_graphql_api_example.ipynb`**](detections_graphql_api_example.ipynb) — Search and aggregate threat detections (`detections-v2.graphql`)
- [**`events_graphql_api_example.ipynb`**](events_graphql_api_example.ipynb) — Retrieve normalized sensor telemetry events (`events-v1.graphql`)
- [**`identity_graphql_api_example.ipynb`**](identity_graphql_api_example.ipynb) — Identity (ITDR) providers, identities, compromise breaches, posture findings, and report types (`identity-*.graphql`)
- [**`live_endpoint_search_graphql_api_example.ipynb`**](live_endpoint_search_graphql_api_example.ipynb) — Live Endpoint Search and Live Discover GraphQL operations (`live-endpoint-search-v1.graphql`)
- [**`threat_timeline_graphql_api_example.ipynb`**](threat_timeline_graphql_api_example.ipynb) — Search process lineage items (`threat-timeline-v2.graphql`)

---

## 📚 Related Documentation

- [**GraphQL Suite Overview**](../../../docs/graphql/README.md)
- [**Cases GraphQL Guide**](../../../docs/graphql/cases_graphql_guide.md)
- [**Detections GraphQL Guide**](../../../docs/graphql/detections_graphql_guide.md)
- [**Events GraphQL Guide**](../../../docs/graphql/events_graphql_guide.md)
- [**Identity (ITDR) GraphQL Guide**](../../../docs/graphql/identity_graphql_guide.md)
- [**Live Endpoint Search GraphQL Guide**](../../../docs/graphql/live_endpoint_search_graphql_guide.md)
- [**Threat Timeline GraphQL Guide**](../../../docs/graphql/threat_timeline_graphql_guide.md)

---

## 🚀 Quick Start

```python
from fusion_api import FusionClient, GraphQL

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    resp = client.post(
        GraphQL.TAEGIS,
        data={"query": "...", "variables": {...}},
    )
```
