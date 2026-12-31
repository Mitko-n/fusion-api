# Common Service API Guide (`Common`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Manage security alerts, directory users, user groups, admin roles, and alert actions using `fusion-api`.

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Security Alerts** | `Common.ALERTS` | `/common/v1/alerts` | `get()` |
| **Single Alert Detail** | `Common.ALERT_DETAIL` | `/common/v1/alerts/{id}` | `get(id=...)` |
| **Alert Actions** | `Common.ALERT_ACTIONS` | `/common/v1/alerts/{id}/actions` | `post()` |
| **Directory Users** | `Common.USERS` | `/common/v1/directory/users` | `get()`, `post()` |
| **User Detail** | `Common.USER_DETAIL` | `/common/v1/directory/users/{id}` | `get()`, `patch()`, `delete()` |
| **User Groups** | `Common.USER_GROUPS` | `/common/v1/directory/user-groups`| `get()`, `post()` |
| **Admin Roles** | `Common.ADMIN_ROLES` | `/common/v1/directory/admin-roles` | `get()` |

---

## 2. Usage Examples

### Reading & Acknowledging Alerts

```python
from fusion_api import FusionClient, Common

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # 1. Read high-severity alerts
    alerts = client.get(Common.ALERTS, params={"severity": "high", "pageSize": 10})
    items = alerts.get("items", [])
    print(f"Retrieved {len(items)} high-severity alerts.")

    # 2. Acknowledge an alert
    if items:
        target_alert_id = items[0]["id"]
        client.post(
            Common.ALERT_ACTIONS,
            id=target_alert_id,
            data={"action": "acknowledge"},
        )
        print(f"✓ Acknowledged alert: {target_alert_id}")
```

### Directory Users & Roles

```python
# List directory users
users = client.get(Common.USERS, params={"pageSize": 50})
print(f"Total directory users: {len(users.get('items', []))}")

# List available admin roles
roles = client.get(Common.ADMIN_ROLES)
print(f"Available admin roles: {len(roles.get('items', []))}")
```
