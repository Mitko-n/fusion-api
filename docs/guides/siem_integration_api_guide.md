# SIEM Integration API Guide (`Siem`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Ingest raw security events and alerts into SIEM platforms (Splunk, Microsoft Sentinel, Elasticsearch) using `fusion-api`.

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **SIEM Events** | `Siem.EVENTS` | `/siem/v1/events` | `get()` |
| **SIEM Alerts** | `Siem.ALERTS` | `/siem/v1/alerts` | `get()` |

---

## 2. Usage Examples

```python
from fusion_api import FusionClient, Siem

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # 1. Read events with cursor pagination
    events_resp = client.get(Siem.EVENTS, params={"limit": 500})
    events = events_resp.get("items", [])
    print(f"Retrieved {len(events)} SIEM events for ingestion.")

    # 2. Read SIEM alerts
    alerts_resp = client.get(Siem.ALERTS, params={"limit": 100})
    print(f"Retrieved {len(alerts_resp.get('items', []))} SIEM alerts.")
```
