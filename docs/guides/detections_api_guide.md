# Detections API Guide (`Detections`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Retrieve threat detections and investigative context across endpoints and cloud environments using `fusion-api`.

> [!WARNING]
> **Legacy REST API:** Prefer `GraphQL.TAEGIS` (`detections-v2.graphql`) for new integrations. See the [Detections GraphQL Guide](../graphql/detections_graphql_guide.md) and [GraphQL API Reference](../graphql_reference.md).

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Detections List / Query** | `Detections.DETECTIONS` | `/detections/v1/detections` | `get()`, `post()` |
| **Detection Detail** | `Detections.DETECTION_DETAIL` | `/detections/v1/detections/{id}` | `get(id=...)` |

---

## 2. Usage Examples

### Querying Detections by ID

Note: Sophos Fusion requires the `ids` query parameter when fetching specific detection records via GET.

```python
from fusion_api import FusionClient, Detections

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # Query specific detection IDs
    detections = client.get(
        Detections.DETECTIONS,
        params={"ids": "det-1234,det-5678"},
    )
    for det in detections.get("items", []):
        print(f"ID: {det['id']}, Severity: {det.get('severity')}, Threat: {det.get('name')}")
```

### Reading Single Detection

```python
detection = client.get(Detections.DETECTION_DETAIL, id="det-1234")
print(f"Detection details: {detection}")
```
