#!/usr/bin/env python3
"""Basic usage examples for Sophos Fusion HTTP API SDK (Synchronous).

Demonstrates core HTTP operations using FusionClient and domain StrEnum classes:
- Client initialization with config.ini
- Listing endpoints with automatic pagination
- Reading alerts and endpoint policies
- Checking client type and tenant scope

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure repository root and examples helpers are importable
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file, print_data

from fusion_api import Common, Endpoint, FusionClient


def main() -> None:
    """Run basic synchronous API examples."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Basic Synchronous Examples ===\n")
    print(f"Using configuration: {config_path}")

    with FusionClient(config_path=config_path, profile="tenant") as client:
        # 1. Scope and Client type
        print(f"\n1. Client scope type: {client.get_client_type()}")
        print(f"   Active Tenant ID: {client.get_tenant_id()}")

        # 2. Get endpoint inventory (transparent auto-pagination)
        print("\n2. Fetching endpoints inventory...")
        endpoints_resp = client.get(Endpoint.ENDPOINTS, params={"pageSize": 50})
        endpoints = endpoints_resp.get("items", [])
        print(f"✓ Found {len(endpoints)} endpoints")
        if endpoints:
            print_data(endpoints, title="Endpoints")

        # 3. Read specific endpoint details
        if endpoints:
            sample_id = endpoints[0]["id"]
            print(f"\n3. Fetching single endpoint detail: {sample_id}...")
            single = client.get(Endpoint.ENDPOINTS, id=sample_id)
            print(f"✓ Hostname: {single.get('hostname')}")
            print(f"✓ Operating System: {single.get('os', {}).get('name')}")
            print(f"✓ Health: {single.get('health', {}).get('overall')}")

        # 4. Get recent alerts
        print("\n4. Fetching recent alerts...")
        alerts_resp = client.get(Common.ALERTS, params={"pageSize": 5})
        alerts = alerts_resp.get("items", [])
        print(f"✓ Found {len(alerts)} alerts")
        if alerts:
            print_data(alerts, title="Recent Alerts (Up to 5)")

        # 5. Fetch endpoint policies
        print("\n5. Fetching endpoint policies...")
        policies_resp = client.get(Endpoint.POLICIES, params={"pageSize": 10})
        policies = policies_resp.get("items", [])
        print(f"✓ Found {len(policies)} policies")
        if policies:
            print_data(policies, title="Policies")

    print("\n=== Basic Synchronous Examples Completed Successfully ===")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
