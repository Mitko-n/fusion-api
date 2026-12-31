#!/usr/bin/env python3
"""Basic Asynchronous Usage Examples for Sophos Fusion HTTP API SDK.

Demonstrates:
- Non-blocking client initialization via AsyncFusionClient
- Concurrent collection fetching using asyncio.TaskGroup()
- Single item inspection and alert queries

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

from utils_api import find_credentials_file

from fusion_api import AsyncFusionClient, Common, Endpoint


async def main() -> None:
    """Run basic asynchronous API examples."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Basic Asynchronous Examples ===\n")
    print(f"Using configuration: {config_path}")

    async with AsyncFusionClient(config_path=config_path, profile="tenant") as client:
        # 1. Client context info
        print(f"1. Connected scope: {client.get_client_type()}")
        print(f"   Active Tenant ID: {client.get_tenant_id()}")

        # 2. Concurrently read endpoints and alerts
        print("\n2. Concurrently reading endpoints and alerts...")
        async with asyncio.TaskGroup() as tg:
            endpoints_task = tg.create_task(client.get(Endpoint.ENDPOINTS, params={"pageSize": 25}))
            alerts_task = tg.create_task(client.get(Common.ALERTS, params={"pageSize": 10}))

        endpoints_resp = endpoints_task.result()
        alerts_resp = alerts_task.result()

        endpoints = endpoints_resp.get("items", []) if isinstance(endpoints_resp, dict) else []
        alerts = alerts_resp.get("items", []) if isinstance(alerts_resp, dict) else []

        print(f"✓ Retrieved {len(endpoints)} endpoints")
        print(f"✓ Retrieved {len(alerts)} alerts")

        # 3. Read specific endpoint details asynchronously
        if endpoints:
            first_id = endpoints[0]["id"]
            print(f"\n3. Fetching single endpoint detail for {first_id}...")
            detail = await client.get(Endpoint.ENDPOINTS, id=first_id)
            print(f"✓ Hostname: {detail.get('hostname')}")
            print(f"✓ Health: {detail.get('health', {}).get('overall')}")

    print("\n=== Basic Asynchronous Examples Completed ===")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
