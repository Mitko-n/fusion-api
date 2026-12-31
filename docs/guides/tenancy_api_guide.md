# Tenancy API Guide (`Tenancy`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Partner and Organization multi-tenant management: listing customer tenants, inspecting tenant regions, and managing context switching.

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Partner Tenants** | `Tenancy.PARTNER_TENANTS` | `/partner/v1/tenants` | `get()` |
| **Organization Tenants** | `Tenancy.ORGANIZATION_TENANTS` | `/organization/v1/tenants` | `get()` |

---

## 2. Usage Examples

```python
from fusion_api import FusionClient, Tenancy, Endpoint

with FusionClient(config_path=".credentials/config.ini", profile="partner") as client:
    # 1. List managed customer tenants
    tenants = client.get(Tenancy.PARTNER_TENANTS, params={"pageSize": 100})
    for tenant in tenants.get("items", []):
        print(f"Customer: {tenant.get('name')} (ID: {tenant['id']}, Region: {tenant.get('dataRegion')})")

    # 2. Context switching to a tenant
    first = tenants["items"][0]
    client.select_tenant(first["id"], first["apiHosts"]["dataRegion"])

    # All operations are now tenant-scoped
    endpoints = client.get(Endpoint.ENDPOINTS)
    print(f"Tenant '{first['name']}' has {len(endpoints['items'])} endpoints.")

    # Revert to partner owner context
    client.select_owner()
```
