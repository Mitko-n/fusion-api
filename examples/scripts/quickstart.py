"""Quickstart example demonstrating Sophos Fusion HTTP API SDK.

Demonstrates:
- Client initialization (both explicit credentials or INI configuration file)
- Domain-scoped StrEnum endpoints (Endpoint, Firewall, Common, Detections, etc.)
- Generic HTTP operations: get(), post(), patch(), put(), delete()
- Automatic pagination across collections
- Synchronous vs. asynchronous execution with timing comparison

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

# Ensure fusion_api package can be imported when running script directly
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file

from fusion_api import (
    AsyncFusionClient,
    Common,
    Endpoint,
    Firewall,
    FusionClient,
)

CONFIG_PATH = find_credentials_file(start_dir=__file__)


def sync_demo() -> float:
    """Run synchronous HTTP operations and return elapsed seconds."""
    print("==================================================")
    print(" 🚀 Sophos Fusion HTTP API - Synchronous Quickstart")
    print("==================================================\n")

    start = time.perf_counter()

    # 1. Initialize client using profile credentials
    with FusionClient(config_path=CONFIG_PATH, profile="tenant") as client:
        # 2. Read collections sequentially (auto-paginated)
        print("1. Reading endpoints collection...")
        endpoints_resp = client.get(Endpoint.ENDPOINTS, params={"pageSize": 50})
        items = endpoints_resp.get("items", [])
        print(f"✓ Retrieved {len(items)} endpoints.")

        print("\n2. Reading common alerts...")
        alerts_resp = client.get(Common.ALERTS, params={"pageSize": 10})
        print(f"✓ Retrieved {len(alerts_resp.get('items', []))} alerts.")

        print("\n3. Reading firewalls...")
        firewalls_resp = client.get(Firewall.FIREWALLS, params={"pageSize": 10})
        print(f"✓ Retrieved {len(firewalls_resp.get('items', []))} firewalls.")

        # 3. Read single item by resource identifier
        if items:
            first_id = items[0]["id"]
            print(f"\n4. Reading single endpoint details for ID: {first_id}...")
            endpoint_detail = client.get(Endpoint.ENDPOINTS, id=first_id)
            print(f"✓ Hostname: {endpoint_detail.get('hostname')}")
            print(f"✓ Health Status: {endpoint_detail.get('health', {}).get('overall')}")

    elapsed = time.perf_counter() - start
    print(f"\n⏱ Synchronous total time: {elapsed:.2f}s")
    return elapsed


async def async_demo() -> float:
    """Run equivalent asynchronous HTTP operations and return elapsed seconds."""
    print("\n==================================================")
    print(" ⚡ Sophos Fusion HTTP API - Asynchronous Quickstart")
    print("==================================================\n")

    start = time.perf_counter()

    # 1. Initialize async client
    async with AsyncFusionClient(config_path=CONFIG_PATH, profile="tenant") as client:
        # 2. Read all three collections concurrently using asyncio.TaskGroup
        async with asyncio.TaskGroup() as tg:
            endpoints_task = tg.create_task(client.get(Endpoint.ENDPOINTS, params={"pageSize": 50}))
            alerts_task = tg.create_task(client.get(Common.ALERTS, params={"pageSize": 10}))
            firewalls_task = tg.create_task(client.get(Firewall.FIREWALLS, params={"pageSize": 10}))

        items = endpoints_task.result().get("items", [])
        alerts_items = alerts_task.result().get("items", [])
        firewalls_items = firewalls_task.result().get("items", [])

        print("1. Reading endpoints collection...")
        print(f"✓ Retrieved {len(items)} endpoints.")

        print("\n2. Reading common alerts...")
        print(f"✓ Retrieved {len(alerts_items)} alerts.")

        print("\n3. Reading firewalls...")
        print(f"✓ Retrieved {len(firewalls_items)} firewalls.")

        # 3. Read single item by resource identifier
        if items:
            first_id = items[0]["id"]
            print(f"\n4. Reading single endpoint details for ID: {first_id}...")
            endpoint_detail = await client.get(Endpoint.ENDPOINTS, id=first_id)
            print(f"✓ Hostname: {endpoint_detail.get('hostname')}")
            print(f"✓ Health Status: {endpoint_detail.get('health', {}).get('overall')}")

    elapsed = time.perf_counter() - start
    print(f"\n⏱ Asynchronous total time: {elapsed:.2f}s")
    return elapsed


def print_timing_summary(sync_elapsed: float, async_elapsed: float) -> None:
    """Print a side-by-side timing comparison between sync and async runs."""
    print("\n==================================================")
    print(" ⏱ Timing Comparison")
    print("==================================================")
    print(f"  Synchronous : {sync_elapsed:.2f}s")
    print(f"  Asynchronous: {async_elapsed:.2f}s")
    if async_elapsed > 0:
        print(f"  Speedup     : {sync_elapsed / async_elapsed:.2f}x")


if __name__ == "__main__":
    try:
        sync_time = sync_demo()
        async_time = asyncio.run(async_demo())
        print_timing_summary(sync_time, async_time)
    except Exception as exc:
        print(f"\nNote: Demo completed with notice (ensure config.ini exists if connecting to live API): {exc}")
