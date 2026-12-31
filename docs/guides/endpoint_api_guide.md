# Endpoint API Guide (`Endpoint`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Manage endpoints, isolation, tamper protection, settings, policies, and groups using `fusion-api`.

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Endpoints Inventory** | `Endpoint.ENDPOINTS` | `/endpoint/v1/endpoints` | `get()` |
| **Single Endpoint Detail** | `Endpoint.ENDPOINT_DETAIL` | `/endpoint/v1/endpoints/{endpointId}` | `get(id=...)`, `delete(id=...)` |
| **Endpoint Restore (Bulk)** | `Endpoint.ENDPOINTS_RESTORE` | `/endpoint/v1/endpoints/restore` | `post(data={"ids": [...]})` |
| **Endpoint Restore (Single)** | `Endpoint.ENDPOINT_RESTORE` | `/endpoint/v1/endpoints/{endpointId}/restore` | `post(id=...)` |
| **Endpoint Isolation** | `Endpoint.ISOLATION` | `/endpoint/v1/endpoints/{id}/isolation` | `get()`, `patch()` |
| **Endpoint Isolation (Bulk)** | `Endpoint.BULK_ISOLATION` | `/endpoint/v1/endpoints/isolation` | `post()` |
| **Tamper Protection** | `Endpoint.TAMPER_PROTECTION` | `/endpoint/v1/endpoints/{id}/tamper-protection` | `get()`, `post()` |
| **Global Settings** | `Endpoint.SETTINGS` | `/endpoint/v1/settings` | `get()`, `patch()` |
| **Policy Summary** | `Endpoint.POLICY_SUMMARY` | `/endpoint/v1/endpoints/{id}/policy-summary` | `get()` |
| **Policies** | `Endpoint.POLICIES` | `/endpoint/v1/policies` | `get()`, `post()` |
| **Policy Detail** | `Endpoint.POLICY_DETAIL` | `/endpoint/v1/policies/{id}` | `get()`, `patch()`, `delete()` |
| **Endpoint Groups** | `Endpoint.GROUPS` | `/endpoint/v1/endpoint-groups` | `get()`, `post()` |
| **Group Detail** | `Endpoint.GROUP_DETAIL` | `/endpoint/v1/endpoint-groups/{id}` | `get()`, `patch()`, `delete()` |
| **Software Downloads** | `Endpoint.DOWNLOADS` | `/endpoint/v1/downloads` | `get()` |

---

## 2. Usage Examples

### Listing Endpoints with Pagination

```python
from fusion_api import FusionClient, Endpoint

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # Automatic pagination aggregates all pages transparently
    endpoints_resp = client.get(Endpoint.ENDPOINTS, params={"pageSize": 100})
    endpoints = endpoints_resp.get("items", [])
    print(f"Total endpoints found: {len(endpoints)}")

    for ep in endpoints:
        print(f"ID: {ep['id']}, Host: {ep.get('hostname')}, Health: {ep.get('health', {}).get('overall')}")
```

### Reading Single Endpoint Details

```python
endpoint_id = "00000000-0000-0000-0000-000000000102"
detail = client.get(Endpoint.ENDPOINTS, id=endpoint_id)
print(f"OS: {detail['os']['name']}, IPv4: {detail['ipv4Addresses']}")
```

### Managing Endpoint Isolation

```python
# Check isolation status
status = client.get(Endpoint.ISOLATION, id=endpoint_id)
print(f"Isolated: {status.get('isolated')}")

# Isolate endpoint
client.patch(
    Endpoint.ISOLATION,
    id=endpoint_id,
    data={"enabled": True, "comment": "Compromised host isolated by SOC"},
)

# Remove isolation
client.patch(
    Endpoint.ISOLATION,
    id=endpoint_id,
    data={"enabled": False, "comment": "Cleared by SOC"},
)
# Note: For bulk isolation across multiple endpoints, use:
# client.post(Endpoint.BULK_ISOLATION, data={"enabled": True, "ids": [...], "comment": "..."})
```

### Managing Tamper Protection

```python
# Check tamper protection
tp = client.get(Endpoint.TAMPER_PROTECTION, id=endpoint_id)
print(f"Tamper protection enabled: {tp.get('enabled')}")

# Toggle tamper protection
client.post(
    Endpoint.TAMPER_PROTECTION,
    id=endpoint_id,
    data={"enabled": False},
)
```

### Restoring Deleted Endpoints

```python
# Restore a single deleted endpoint (HTTP 202 Accepted)
client.post(Endpoint.ENDPOINT_RESTORE, id=endpoint_id)

# Restore multiple deleted endpoints (1–100 unique endpoint UUIDs)
client.post(Endpoint.ENDPOINTS_RESTORE, data={"ids": [endpoint_id]})
```

---

## 3. Asynchronous Pattern

```python
import asyncio
from fusion_api import AsyncFusionClient, Endpoint


async def main():
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        resp = await client.get(Endpoint.ENDPOINTS, params={"pageSize": 50})
        print(f"Retrieved {len(resp.get('items', []))} endpoints asynchronously.")


asyncio.run(main())
```
