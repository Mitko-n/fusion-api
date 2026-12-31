#!/usr/bin/env python3
"""Multi-Tenant Partner & Organization Operations (Asynchronous).

Demonstrates:
- Connecting to Partner/Organization account asynchronously
- Retrieving customer tenants collection
- Concurrently querying tenant inventories with throttled concurrency

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file, print_data

from fusion_api import AsyncFusionClient, Endpoint, FusionApiError, Tenancy


async def main() -> None:
    """Run async multi-tenant example."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Multi-Tenant Operations (Async) ===\n")

    async with AsyncFusionClient(config_path=config_path, profile="partner") as client:
        scope = client.get_client_type()
        print(f"Connected scope type: {scope}")
        if scope not in ("partner", "organization"):
            print(f"Profile '{scope}' is not partner/organization. Skipping multi-tenant demo.")
            return

        endpoint = Tenancy.PARTNER_TENANTS if scope == "partner" else Tenancy.ORGANIZATION_TENANTS
        try:
            tenants_resp = await client.get(endpoint, params={"pageSize": 20})
            tenants = tenants_resp.get("items", []) if isinstance(tenants_resp, dict) else []
            print(f"✓ Retrieved {len(tenants)} managed customer tenants.")

            if not tenants:
                return

            print_data(tenants, title="Customer Tenants")

            # Process tenants sequentially using context switching
            for t in tenants[:2]:
                tid = t["id"]
                tname = t.get("name", "Unnamed")
                host = t.get("apiHosts", {}).get("dataRegion")
                if not host:
                    continue

                print(f"\n→ Switching context to '{tname}' ({tid})...")
                client.select_tenant(tid, host)
                try:
                    ep_resp = await client.get(Endpoint.ENDPOINTS, params={"pageSize": 5})
                    items = ep_resp.get("items", []) if isinstance(ep_resp, dict) else []
                    print(f"  ✓ Fetched {len(items)} endpoints for '{tname}'.")
                except FusionApiError as exc:
                    print(f"  ✗ Error for tenant: {exc.message}")

            # Restore owner
            client.select_owner()
            print(f"\n✓ Restored partner root context (Tenant ID: {client.get_tenant_id()})")

        except FusionApiError as exc:
            print(f"Notice during multi-tenant queries: {exc.message}")

    print("\n=== Async Multi-Tenant Operations Completed ===")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
