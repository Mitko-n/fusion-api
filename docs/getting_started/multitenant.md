# Multi-Tenant Partner & Organization Operations

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A guide for Managed Service Providers (MSPs) and Enterprise Organizations managing hundreds of sub-tenants through Sophos Fusion.

---

## 1. Authentication for Partners & Organizations

Connect with a partner or organization profile:

```python
from fusion_api import FusionClient, Tenancy

with FusionClient(config_path=".credentials/config.ini", profile="partner") as client:
    print(f"Scope: {client.get_client_type()}")  # 'partner'

    # List all managed customer tenants
    tenants_resp = client.get(Tenancy.PARTNER_TENANTS, params={"pageSize": 100})
    tenants = tenants_resp.get("items", [])
    print(f"Managing {len(tenants)} customer tenants.")
```

---

## 2. Dynamic Context Switching

Seamlessly switch your active tenant context without re-authenticating:

```python
for tenant in tenants:
    tenant_id = tenant["id"]
    api_host = tenant["apiHosts"]["dataRegion"]

    # 1. Activate tenant context
    client.select_tenant(tenant_id, api_host)

    # 2. Run operations scoped to this tenant
    endpoints = client.get(Endpoint.ENDPOINTS, params={"pageSize": 50})
    print(f"Tenant {tenant['name']}: {len(endpoints['items'])} endpoints")

# 3. Restore partner owner context when finished
client.select_owner()
```

---

## 3. Asynchronous Multi-Tenant Processing

```python
import asyncio
from fusion_api import AsyncFusionClient, Tenancy, Common


async def process_tenants():
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="partner") as client:
        tenants_resp = await client.get(Tenancy.PARTNER_TENANTS)
        for tenant in tenants_resp.get("items", []):
            client.select_tenant(tenant["id"], tenant["apiHosts"]["dataRegion"])
            alerts = await client.get(Common.ALERTS, params={"pageSize": 10})
            print(f"Tenant {tenant.get('name')}: {len(alerts.get('items', []))} alerts")
        client.select_owner()


asyncio.run(process_tenants())
```

---

## 4. Concurrent Multi-Tenant Orchestration (`fusion_api.multitenant`)

For scaled `LIST -> optional ACT_ON` workflows with CSV validation, two-level semaphore rate limiting, `contextvars`-isolated tenant contexts, and per-tenant/per-item failure isolation, use `fusion_api.multitenant` (also re-exported from `fusion_api`):

```python
import asyncio
from fusion_api import AsyncFusionClient, Common, load_tenants, print_results, process_all_tenants


async def list_alerts(client, *, page_size: int = 25):
    resp = await client.get(Common.ALERTS, params={"pageSize": page_size})
    return resp.get("items", []) if isinstance(resp, dict) else []


async def main():
    tenants = load_tenants(".credentials/tenants.csv.example")
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="partner") as client:
        results = await process_all_tenants(
            client,
            tenants,
            list_resources=list_alerts,
            list_kwargs={"page_size": 25},
            act_on_resource=None,
            max_concurrent_tenants=5,
        )
    print_results(results, resource_name="alerts")


asyncio.run(main())
```

See the dedicated notebooks and guides in [`examples/notebooks/multitenant/`](../../examples/notebooks/multitenant/README.md):
- **Worked example (root `.credentials/mss_fw_tenants.csv`, firewalls & firewall-product alerts)**: [multitenant_orchestration.ipynb](../../examples/notebooks/multitenant/multitenant_orchestration.ipynb) · [multitenant_orchestration_guide.md](../../examples/notebooks/multitenant/multitenant_orchestration_guide.md)
- **Copy-and-customize starter template (8-step walkthrough)**: [multitenant_template.ipynb](../../examples/notebooks/multitenant/multitenant_template.ipynb) · [multitenant_template_guide.md](../../examples/notebooks/multitenant/multitenant_template_guide.md)
- **Orchestration SDK documentation**: [Multi-Tenant API Reference](../guides/multitenant_api_reference.md) · [Multi-Tenant Architecture](../guides/multitenant_architecture.md)
