#!/usr/bin/env python3
"""Firewall Management API Operations (Asynchronous).

Demonstrates:
- Non-blocking inventorying of firewalls and firewall groups concurrently
- Fetching firmware versions in parallel

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file

from fusion_api import AsyncFusionClient, Firewall


async def main() -> None:
    """Run async firewall management operations."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Firewall Operations (Async) ===\n")

    async with AsyncFusionClient(config_path=config_path, profile="tenant") as client:
        print("1. Concurrently querying firewalls, groups, and firmware versions...")

        async def _safe_get(endpoint: Firewall, **kwargs: Any) -> dict[str, Any] | Exception:
            """Perform an async GET request and return the payload or error."""
            try:
                return await client.get(endpoint, **kwargs)
            except Exception as exc:
                return exc

        async with asyncio.TaskGroup() as tg:
            fw_task = tg.create_task(_safe_get(Firewall.FIREWALLS, params={"pageSize": 20}))
            grp_task = tg.create_task(_safe_get(Firewall.GROUPS))
            fwv_task = tg.create_task(_safe_get(Firewall.FIRMWARE_VERSIONS))

        fw_resp, grp_resp, fwv_resp = fw_task.result(), grp_task.result(), fwv_task.result()

        if not isinstance(fw_resp, Exception):
            firewalls = fw_resp.get("items", []) if isinstance(fw_resp, dict) else []
            print(f"✓ Firewalls: Retrieved {len(firewalls)} entries.")
        else:
            print(f"  Notice querying firewalls: {fw_resp}")

        if not isinstance(grp_resp, Exception):
            groups = grp_resp.get("items", []) if isinstance(grp_resp, dict) else []
            print(f"✓ Groups: Retrieved {len(groups)} firewall groups.")
        else:
            print(f"  Notice querying firewall groups: {grp_resp}")

        if not isinstance(fwv_resp, Exception):
            fwv = fwv_resp.get("items", []) if isinstance(fwv_resp, dict) else []
            print(f"✓ Firmware Versions: Retrieved {len(fwv)} entries.")
        else:
            print(f"  Notice querying firmware versions: {fwv_resp}")

    print("\n=== Async Firewall Operations Completed ===")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
