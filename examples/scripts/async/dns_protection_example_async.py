#!/usr/bin/env python3
"""DNS Protection API Example (Asynchronous).

Demonstrates:
- Concurrently querying DNS locations, policies, and internal domains
- Efficient non-blocking data aggregation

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

from fusion_api import AsyncFusionClient, DnsProtection


async def main() -> None:
    """Run DNS protection async queries."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - DNS Protection (Async) ===\n")

    async with AsyncFusionClient(config_path=config_path, profile="tenant") as client:
        print("1. Concurrently requesting locations, policies, and internal domains...")

        async def _safe_get(endpoint: DnsProtection) -> dict | Exception:
            """Perform an async GET request and return the payload or error."""
            try:
                return await client.get(endpoint)
            except Exception as exc:
                return exc

        async with asyncio.TaskGroup() as tg:
            loc_task = tg.create_task(_safe_get(DnsProtection.LOCATIONS))
            pol_task = tg.create_task(_safe_get(DnsProtection.POLICIES))
            dom_task = tg.create_task(_safe_get(DnsProtection.INTERNAL_DOMAINS))

        results = [loc_task.result(), pol_task.result(), dom_task.result()]

        for name, res in zip(["Locations", "Policies", "Internal Domains"], results, strict=True):
            if isinstance(res, Exception):
                print(f"  Notice querying {name}: {res}")
            else:
                items = res.get("items", []) if isinstance(res, dict) else []
                print(f"✓ {name}: Retrieved {len(items)} records.")

    print("\n=== Async DNS Protection Example Completed ===")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
