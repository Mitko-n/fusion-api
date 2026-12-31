# GraphQL API Suite - Guides Hub

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

All GraphQL operations in `fusion-api` are executed through `GraphQL.TAEGIS` using `FusionClient.post(GraphQL.TAEGIS, data={"query": ..., "variables": ...})` or `await AsyncFusionClient.post(GraphQL.TAEGIS, data=...)`.

---

## Available Guides

| Guide | Schema | Key Queries & Mutations |
| :--- | :--- | :--- |
| **[Events GraphQL Guide](./events_graphql_guide.md)** | `events-v1.graphql` | `events` |
| **[Detections GraphQL Guide](./detections_graphql_guide.md)** | `detections-v2.graphql` | `detectionSearch`, `detectionAggregatesBySeverity`, `detectionRetrieveById`, `detectionUpdateResolutionInfo` |
| **[Cases GraphQL Guide](./cases_graphql_guide.md)** | `cases-v2.graphql` | `cases`, `case`, `createCase`, `updateCase`, `addEvidenceToCase`, `addCaseComment` |
| **[Threat Timeline GraphQL Guide](./threat_timeline_graphql_guide.md)** | `threat-timeline-v2.graphql` | `searchLineage`, `processLineageTreeSearch`, `lineageNodeTopRelatedEvents`, `enrichNode`, `enrichmentJobs` |
| **[Live Endpoint Search GraphQL Guide](./live_endpoint_search_graphql_guide.md)** | `live-endpoint-search-v1.graphql` | `liveDiscoverEndpointSearch`, `liveDiscoverQueries`, `runLiveDiscoverQuery`, `liveDiscoverQueryRunResults` |
| **[Identity (ITDR) GraphQL Guide](./identity_graphql_guide.md)** | `identity-v1.graphql`, `identity-compromise-v1.graphql`, `identity-findings-v1.graphql`, `identity-posture-v1.graphql` | `identityProviders`, `identities`, `breaches`, `findings`, `identityPostureTypes`, `setFindingStatus` |

> See also the complete **[GraphQL API Reference Catalog](../graphql_reference.md)** for all 12 Sophos Fusion `.graphql` schemas.
