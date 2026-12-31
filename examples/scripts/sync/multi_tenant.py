#!/usr/bin/env python3
"""Multi-Tenant Partner & Organization Operations Example (Synchronous).

Demonstrates:
- Initializing client with partner/organization credentials
- Reading customer tenants collection via Tenancy.PARTNER_TENANTS
- Switching active tenant context via client.select_tenant()
- Executing tenant-scoped HTTP operations (e.g., reading endpoints)
- Reverting to partner root context via client.select_owner()

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file, print_data

from fusion_api import Endpoint, FusionApiError, FusionClient, Tenancy


def main() -> None:
    """Run multi-tenant management example."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Multi-Tenant Operations ===\n")

    # Connect with partner or organization profile
    with FusionClient(config_path=config_path, profile="partner") as client:
        scope = client.get_client_type()
        print(f"Connected scope type: {scope}")

        if scope not in ("partner", "organization"):
            print(f"Current profile is '{scope}'. Multi-tenant listing requires a partner/organization profile.")
            return

        # 1. List managed tenants
        print("\n1. Listing managed customer tenants...")
        endpoint = Tenancy.PARTNER_TENANTS if scope == "partner" else Tenancy.ORGANIZATION_TENANTS
        try:
            tenants_resp = client.get(endpoint, params={"pageSize": 20})
            tenants = tenants_resp.get("items", []) if isinstance(tenants_resp, dict) else []
            print(f"✓ Found {len(tenants)} customer tenants.")

            if not tenants:
                print("No customer tenants available to iterate.")
                return

            print_data(tenants, title="Customer Tenants")

            # 2. Iterate through first 2 tenants and query endpoint inventory
            for idx, tenant in enumerate(tenants[:2], 1):
                tenant_id = tenant["id"]
                tenant_name = tenant.get("name", "Unnamed")
                api_host = tenant.get("apiHosts", {}).get("dataRegion")

                if not api_host:
                    print(f"  [Skip] Tenant '{tenant_name}' has no dataRegion API host.")
                    continue

                print(f"\n2.{idx} Switching context to tenant: '{tenant_name}' ({tenant_id})...")
                client.select_tenant(tenant_id=tenant_id, api_host=api_host)

                try:
                    ep_resp = client.get(Endpoint.ENDPOINTS, params={"pageSize": 10})
                    ep_items = ep_resp.get("items", []) if isinstance(ep_resp, dict) else []
                    print(f"   ✓ Retrieved {len(ep_items)} endpoints for tenant '{tenant_name}'.")
                except FusionApiError as exc:
                    print(f"   ✗ Error reading tenant endpoints: {exc.message} (status: {exc.status_code})")

            # 3. Revert to partner owner context
            print("\n3. Reverting back to partner owner context...")
            client.select_owner()
            print(f"✓ Current active tenant ID: {client.get_tenant_id()} (Owner restored)")

        except FusionApiError as exc:
            print(f"Notice during tenant operations: {exc.message} (status: {exc.status_code})")

    print("\n=== Multi-Tenant Operations Completed ===")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
