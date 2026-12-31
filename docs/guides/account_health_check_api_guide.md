# Account Health Check API Guide (`AccountHealthCheck`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Assess security posture, identify misconfigurations, and manage check snoozing.

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Health Check Results** | `AccountHealthCheck.HEALTH_CHECK` | `/account-health-check/v1/health-check` | `get()` |
| **Snooze Check** | `AccountHealthCheck.SNOOZE` | `/account-health-check/v1/snooze` | `post()` |
| **Unsnooze Check** | `AccountHealthCheck.UNSNOOZE` | `/account-health-check/v1/unsnooze` | `post()` |

---

## 2. Usage Examples

```python
from fusion_api import FusionClient, AccountHealthCheck

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # Read overall health check findings
    health = client.get(AccountHealthCheck.HEALTH_CHECK)
    print(f"Overall status: {health.get('status')}")
    print(f"Failed checks: {health.get('failedChecks', [])}")
```
