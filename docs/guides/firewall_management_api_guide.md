# Firewall Management API Guide (`Firewall`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Manage Sophos XGS Firewalls, device groups, firmware versions, backups, and upgrades using `fusion-api`.

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Firewalls Inventory** | `Firewall.FIREWALLS` | `/firewall/v1/firewalls` | `get()`, `delete()` |
| **Single Firewall Detail** | `Firewall.FIREWALL_DETAIL` | `/firewall/v1/firewalls/{firewallId}` | `get(id=...)` |
| **Firewall Groups** | `Firewall.GROUPS` | `/firewall/v1/firewall-groups` | `get()`, `post()` |
| **Group Detail** | `Firewall.GROUP_DETAIL` | `/firewall/v1/firewall-groups/{id}` | `get()`, `patch()`, `delete()` |
| **Firewall Backups** | `Firewall.BACKUPS` | `/firewall/v1/firewalls/{id}/backups` | `get()`, `post()` |
| **Firmware Upgrades** | `Firewall.UPGRADES` | `/firewall/v1/firewalls/{id}/upgrades` | `get()`, `post()` |
| **Firmware Versions** | `Firewall.FIRMWARE_VERSIONS`| `/firewall/v1/firmware-versions` | `get()` |

---

## 2. Usage Examples

### Listing Firewalls & Firmware

```python
from fusion_api import FusionClient, Firewall

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # 1. Read firewalls
    firewalls = client.get(Firewall.FIREWALLS, params={"pageSize": 50})
    for fw in firewalls.get("items", []):
        print(f"Name: {fw.get('name')}, Serial: {fw.get('serialNumber')}, Version: {fw.get('firmwareVersion')}")

    # 2. Check firmware catalog
    firmwares = client.get(Firewall.FIRMWARE_VERSIONS)
    print(f"Available firmwares: {len(firmwares.get('items', []))}")
```

### Reading Backups for a Firewall

```python
fw_id = "your-firewall-id"
backups = client.get(Firewall.BACKUPS, id=fw_id)
print(f"Total backups: {len(backups.get('items', []))}")
```

---

## 3. Asynchronous Pattern

```python
import asyncio
from fusion_api import AsyncFusionClient, Firewall


async def main():
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        async with asyncio.TaskGroup() as tg:
            fw_task = tg.create_task(client.get(Firewall.FIREWALLS))
            grp_task = tg.create_task(client.get(Firewall.GROUPS))

        firewalls = fw_task.result()
        groups = grp_task.result()
        print(f"Firewalls: {len(firewalls.get('items', []))}, Groups: {len(groups.get('items', []))}")


asyncio.run(main())
```
