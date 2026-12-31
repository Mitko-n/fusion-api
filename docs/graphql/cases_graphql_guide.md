# Cases GraphQL Guide (`cases-v2.graphql`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Guide to managing investigation cases, evidence, comments, and auto-case rules via `GraphQL.TAEGIS` using `cases-v2.graphql`.

---

## 1. Schema Overview (`cases-v2.graphql`)

| Operation | Type | Arguments | Description |
| :--- | :--- | :--- | :--- |
| `cases` | Query | `arguments: CasesArguments!` | List/search investigation cases |
| `case` | Query | `arguments: CaseArguments!` | Retrieve a single case by ID |
| `caseEvidence` | Query | `arguments: CaseEvidenceArguments!` | Retrieve attached evidence for a case |
| `caseComments` | Query | `arguments: CaseCommentsArguments!` | List comments on a case |
| `createCase` | Mutation | `input: CreateCaseInput!` | Create a new investigation case |
| `updateCase` | Mutation | `input: UpdateCaseInput!` | Update case status, verdict, assignee, or fields |
| `addEvidenceToCase` | Mutation | `input: AddEvidenceToCaseInput!` | Attach detections/events as evidence |
| `addCaseComment` | Mutation | `input: AddCaseComment!` | Add a comment to a case |

---

## 2. Synchronous Query (`FusionClient`)

```python
from utils_api import print_data

from fusion_api import FusionClient, GraphQL

QUERY = """
query GetCases($args: CasesArguments!) {
    cases(arguments: $args) {
        totalCount
        cases {
            id
            shortId
            title
            severity
            primaryStatus { name title }
            createdAt
        }
    }
}
"""

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    response = client.post(
        GraphQL.TAEGIS,
        data={
            "query": QUERY,
            "variables": {"args": {"pagination": {"offset": {"page": 1, "perPage": 10}}}},
        },
    )
    cases_data = (response.get("data") or {}).get("cases") or {}
    print(f"Total cases: {cases_data.get('totalCount', 0)}")
    print_data(cases_data.get("cases") or [], output_format="json", numbering=True)
```

---

## 3. Asynchronous Mutation (`AsyncFusionClient`)

```python
import asyncio

from utils_api import print_data

from fusion_api import AsyncFusionClient, GraphQL

MUTATION = """
mutation CreateCase($input: CreateCaseInput!) {
    createCase(input: $input) {
        id
        shortId
        title
        primaryStatus { name }
    }
}
"""


async def create_investigation_case(title: str) -> dict:
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        response = await client.post(
            GraphQL.TAEGIS,
            data={"query": MUTATION, "variables": {"input": {"title": title}}},
        )
        return (response.get("data") or {}).get("createCase") or {}


created = asyncio.run(create_investigation_case("Suspicious PowerShell Activity"))
print_data(created, output_format="json")
```

> See [`examples/notebooks/graphql/cases_graphql_api_example.ipynb`](../../examples/notebooks/graphql/cases_graphql_api_example.ipynb) for an interactive sync + async notebook example.
