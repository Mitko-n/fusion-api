# Cases API Guide (`Cases`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Manage security incident cases, investigations, and case metadata using `fusion-api`.

> [!WARNING]
> **Legacy REST API:** Prefer `GraphQL.TAEGIS` (`cases-v2.graphql`) for new integrations. See the [Cases GraphQL Guide](../graphql/cases_graphql_guide.md) and [GraphQL API Reference](../graphql_reference.md).

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Cases Inventory** | `Cases.CASES` | `/cases/v1/cases` | `get()`, `post()` |
| **Case Detail** | `Cases.CASE_DETAIL` | `/cases/v1/cases/{id}` | `get(id=...)`, `patch()` |

---

## 2. Usage Examples

```python
from fusion_api import FusionClient, Cases

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # 1. Read cases collection
    cases = client.get(Cases.CASES, params={"pageSize": 20})
    for case in cases.get("items", []):
        print(f"Case #{case.get('caseNumber')}: {case.get('title')} ({case.get('status')})")

    # 2. Create a new case
    new_case = client.post(
        Cases.CASES,
        data={
            "title": "Investigating suspicious PowerShell execution",
            "description": "Triggered by alert ID 12345",
            "priority": "high",
        },
    )
    print(f"Created case ID: {new_case.get('id')}")
```
