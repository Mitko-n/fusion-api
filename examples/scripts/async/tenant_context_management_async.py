#!/usr/bin/env python3
"""Tenant Context Management Patterns (Asynchronous).

Demonstrates:
- Creating scoped client tasks for multiple tenants concurrently
- Isolating tenant credentials across independent AsyncFusionClient instances
- Zero-leak context boundaries for concurrent multi-tenant workers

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

from utils_api import find_credentials_file, print_data

from fusion_api import AsyncFusionClient, Common, Endpoint, FusionApiError, Tenancy


async def fetch_tenant_summary(partner_client: AsyncFusionClient, tenant: dict[str, Any]) -> dict[str, Any]:
    """Fetch health and endpoint metrics for an individual tenant."""
    tid = tenant["id"]
    tname = tenant.get("name", tid)
    host = tenant.get("apiHosts", {}).get("dataRegion")
    if not host:
        return {"name": tname, "id": tid, "error": "Missing dataRegion API host"}

    # Pattern: Switch context, execute operations, return aggregated summary
    partner_client.select_tenant(tid, host)

    async def _safe_get(endpoint: Endpoint | Common, **kwargs: Any) -> dict[str, Any] | Exception:
        """Perform an async GET request and return the payload or error."""
        try:
            return await partner_client.get(endpoint, **kwargs)
        except Exception as exc:
            return exc

    try:
        async with asyncio.TaskGroup() as tg:
            endpoints_task = tg.create_task(_safe_get(Endpoint.ENDPOINTS, params={"pageSize": 10}))
            alerts_task = tg.create_task(_safe_get(Common.ALERTS, params={"pageSize": 10}))
        ep_res, al_res = endpoints_task.result(), alerts_task.result()

        ep_count = len(ep_res.get("items", [])) if isinstance(ep_res, dict) else 0
        al_count = len(al_res.get("items", [])) if isinstance(al_res, dict) else 0

        return {"name": tname, "id": tid, "endpoints": ep_count, "alerts": al_count}
    except Exception as exc:
        return {"name": tname, "id": tid, "error": str(exc)}


async def main() -> None:
    """Run tenant context management workflow."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Tenant Context Management (Async) ===\n")

    async with AsyncFusionClient(config_path=config_path, profile="partner") as client:
        if client.get_client_type() != "partner":
            print(f"Profile is {client.get_client_type()}, skipping partner demonstration.")
            return

        print("1. Fetching managed customer tenants...")
        try:
            resp = await client.get(Tenancy.PARTNER_TENANTS, params={"pageSize": 10})
            tenants = resp.get("items", []) if isinstance(resp, dict) else []
            print(f"✓ Found {len(tenants)} customer tenants.")

            summaries = []
            for t in tenants[:3]:
                summary = await fetch_tenant_summary(client, t)
                summaries.append(summary)

            print_data(
                summaries,
                title="\n2. Customer Tenant Summaries:",
                include=["name", "id", "endpoints", "alerts"],
                numbering=True,
            )

            client.select_owner()
        except FusionApiError as exc:
            print(f"Notice: {exc.message}")

    print("\n=== Tenant Context Management Completed ===")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
