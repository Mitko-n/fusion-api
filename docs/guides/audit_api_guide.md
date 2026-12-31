# Audit Logging API Guide (`Audit`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Query administrative audit logs and user activity records using `fusion-api`.

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Audit Logs** | `Audit.LOGS` | `/audit/v1/audit-events` | `get()` |

---

## 2. Usage Examples

```python
from fusion_api import FusionClient, Audit

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # Read audit logs with transparent keyset pagination
    logs_resp = client.get(Audit.LOGS, params={"limit": 100})
    logs = logs_resp.get("items", [])
    print(f"Retrieved {len(logs)} audit events.")

    for log in logs[:5]:
        print(f"[{log.get('timestamp')}] {log.get('actor', {}).get('name')}: {log.get('description')}")
```
