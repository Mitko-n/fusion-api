# Identity (ITDR) GraphQL Guide (`identity-*.graphql`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Guide to querying and managing Sophos Identity Detection and Response (ITDR) resources via `GraphQL.TAEGIS` across the four Identity schemas:

- `identity-v1.graphql` — Identity directory inventory, devices, groups, service principals, providers, risk scores (`24 Queries`, `16 Mutations`)
- `identity-compromise-v1.graphql` — Breaches, compromise metrics, monitored domains, and VIP leak monitoring (`8 Queries`, `6 Mutations`)
- `identity-findings-v1.graphql` — Posture findings, security checks, and overall risk scoring (`13 Queries`, `3 Mutations`)
- `identity-posture-v1.graphql` — Posture report definitions and run history (`4 Queries`)

---

## 1. Key Operations Overview

### Common Read Queries
- `identityProviders: [IdentityProvider!]!` — Configured identity providers (`ENTRA`, `ONPREM_AD`, etc.) and statuses
- `identitiesOverview(input: IdentitiesOverviewQuery! = {}): IdentitiesOverview!` — Tenant summary counters (`totalIdentities`, `totalDevices`, `totalGroups`, `totalServicePrincipals`, `domainList`)
- `identities(input: IdentitiesQuery! = {}): IdentitiesQueryResponse!` — Paginated/filtered identities (`total`, `identities`)
- `breaches(query: BreachesQuery! = {}, sorting: BreachesSorting! = {}, paging: BreachesPaging! = {}): BreachesResponse!` — Credential breach records (`total`, `breaches`)
- `findings(query: FindingsQuery! = {}, sorting: FindingsSorting! = {}, paging: FindingsPaging! = {}): FindingsQueryResponse!` — Identity/posture findings (`total`, `findings`)
- `identityPostureTypes: [IdentityPostureReportDefinition!]!` — Available posture report definitions (`type`, `supportedProviderTypes`, `defaultRunInterval`)

### Common Mutations
- `setFindingStatus(id: ID!, status: FindingStatus!, reason: String): Finding` — Triage or update a finding status
- `ignoreCheck(id: ID!): Check` / `unignoreCheck(id: ID!): Check` — Ignore or re-enable a posture check
- `upsertVIP(vip: VIPInput!): Boolean!` / `deleteVIP(externalId: String!): Boolean!` — Manage VIP credential-leak monitoring

---

## 2. Synchronous Queries (`FusionClient`)

```python
from utils_api import print_data

from fusion_api import FusionClient, GraphQL

IDENTITY_OVERVIEW_QUERY = """
query IdentityOverview {
    identityProviders {
        id
        name
        type
        status
    }
    identitiesOverview {
        totalIdentities
        totalDevices
        totalGroups
        totalServicePrincipals
        domainList
    }
    identityPostureTypes {
        type
        defaultRunInterval
        description
    }
}
"""

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    response = client.post(GraphQL.TAEGIS, data={"query": IDENTITY_OVERVIEW_QUERY})
    data = response.get("data") or {}
    print_data(data.get("identityProviders") or [], title="Identity Providers", output_format="json")
    print_data(data.get("identitiesOverview") or {}, title="Identities Overview", output_format="json")
```

### Breaches & Findings Query

```python
BREACHES_AND_FINDINGS_QUERY = """
query BreachesAndFindings {
    breaches {
        total
        breaches {
            thirdpartyId
            domain
            username
            isActive
            plaintextPassword
            publishDate
        }
    }
    findings {
        total
        findings {
            id
            severityLabel
            status
            confidenceScore
            check {
                id
                title
                category
            }
        }
    }
}
"""

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    resp = client.post(GraphQL.TAEGIS, data={"query": BREACHES_AND_FINDINGS_QUERY})
    payload = resp.get("data") or {}
    print("Total breaches:", (payload.get("breaches") or {}).get("total", 0))
    print("Total findings:", (payload.get("findings") or {}).get("total", 0))
```

---

## 3. Asynchronous Queries (`AsyncFusionClient`)

```python
import asyncio

from utils_api import print_data

from fusion_api import AsyncFusionClient, GraphQL

IDENTITIES_QUERY = """
query ListIdentities($input: IdentitiesQuery!) {
    identities(input: $input) {
        total
        identities {
            externalId
            displayName
            status
            userNames
            emails
        }
    }
}
"""


async def fetch_identities() -> dict:
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        response = await client.post(
            GraphQL.TAEGIS,
            data={"query": IDENTITIES_QUERY, "variables": {"input": {}}},
        )
        return (response.get("data") or {}).get("identities") or {}


result = asyncio.run(fetch_identities())
print_data(result.get("identities") or [], title=f"Identities (total={result.get('total', 0)})", output_format="json")
```

---

## 4. See Also

- [**GraphQL API Reference Catalog**](../graphql_reference.md) — Complete tables of all 49 Identity Queries and 25 Identity Mutations
- [**Identity GraphQL Notebook**](../../examples/notebooks/graphql/identity_graphql_api_example.ipynb) — Runnable Jupyter notebook for all four schemas
