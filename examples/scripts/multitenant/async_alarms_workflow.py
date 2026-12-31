#!/usr/bin/env python3
"""Concurrent Multi-Tenant Alarms Workflow using the `fusion_api.multitenant` API.

Demonstrates step-by-step:
1. Reading tenants from `.credentials/mss_fw_tenants.csv` via `fusion_api.multitenant.load_tenants`
2. Authenticating with `AsyncFusionClient` and verifying partner/organization scope
3. Reading alerts (alarms) concurrently across all tenants via `fusion_api.multitenant.process_all_tenants`
4. Acting on all alarms concurrently across all tenants (`Common.ALERT_ACTIONS`)
5. Printing the structured summary with `fusion_api.multitenant.print_results`

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path
from typing import Any, cast

from fusion_api.multitenant import (  # type: ignore[import-not-found]
    JSONDict,
    load_tenants,
    print_results,
    process_all_tenants,
)

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file

from fusion_api import AsyncFusionClient, Common, FusionApiError

TENANTS_CSV = find_credentials_file("mss_fw_tenants.csv", start_dir=__file__)

MAX_CONCURRENT_TENANTS = 5
MAX_CONCURRENT_ACTIONS = 5

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("multitenant-async-alarms")


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for the example."""
    parser = argparse.ArgumentParser(description="Read and act on alarms across all tenants concurrently.")
    parser.add_argument(
        "--action",
        default="acknowledge",
        help="Alert action to execute (default: acknowledge).",
    )
    return parser.parse_args()


async def list_alarms(client: Any, *, page_size: int = 50) -> list[JSONDict]:
    """List alerts (alarms) for the currently selected tenant."""
    resp = await client.get(
        Common.ALERTS,
        params={"pageSize": page_size, "product": ["firewall"]},  # alarms for firewalls
    )
    items = resp.get("items", []) if isinstance(resp, dict) else []
    logger.info("[Step 3] Retrieved %d alarm(s) for active tenant", len(items))
    return cast(list[JSONDict], items)


async def act_on_alarm(
    client: Any,
    alarm: JSONDict,
    *,
    action: str = "acknowledge",
) -> JSONDict:
    """Execute an action on a single alarm for the currently selected tenant."""
    alarm_id = str(alarm["id"])
    resp = await client.post(
        Common.ALERT_ACTIONS,
        id=alarm_id,
        data={"action": action},
    )
    logger.info("[Step 4][LIVE] Alarm %s -> action '%s' succeeded", alarm_id, action)
    return cast(JSONDict, resp) if isinstance(resp, dict) else {"id": alarm_id, "result": resp}


async def main() -> None:
    """Run the example workflow."""
    args = parse_args()

    # ------------------------------------------------------------------
    # Step 1: Read tenants from CSV file using fusion_api.multitenant
    # ------------------------------------------------------------------
    logger.info("[Step 1] Loading tenants from %s...", TENANTS_CSV)
    tenants = load_tenants(TENANTS_CSV)
    logger.info("[Step 1] Loaded %d tenant(s):", len(tenants))
    for idx, tenant in enumerate(tenants, 1):
        logger.info(
            "  %d. %s (id=%s, host=%s)",
            idx,
            tenant.get("showAs") or tenant["name"],
            tenant["id"],
            tenant["apiHost"],
        )

    # ------------------------------------------------------------------
    # Step 2: Authenticate and verify partner/organization scope
    # ------------------------------------------------------------------
    config_path = find_credentials_file(start_dir=__file__)
    logger.info("[Step 2] Verifying partner/organization authentication...")
    async with AsyncFusionClient(config_path=config_path, profile="partner") as client:
        scope = client.get_client_type()
        logger.info("[Step 2] Authenticated with scope: '%s'", scope)
        if scope not in ("partner", "organization"):
            logger.warning("[Step 2] Profile '%s' cannot select tenants. Aborting.", scope)
            return

        # ------------------------------------------------------------------
        # Step 3 & 4: Concurrently read alarms and act
        # ------------------------------------------------------------------
        logger.info(
            "[Step 3-4] Executing action='%s' across %d tenants...",
            args.action,
            len(tenants),
        )

        results = await process_all_tenants(
            cast(Any, client),
            tenants,
            list_resources=list_alarms,
            list_kwargs={"page_size": 50},
            act_on_resource=act_on_alarm,
            act_on_kwargs={"action": args.action},
            max_concurrent_tenants=MAX_CONCURRENT_TENANTS,
            max_concurrent_act_on=MAX_CONCURRENT_ACTIONS,
        )

    # ------------------------------------------------------------------
    # Step 5: Print structured multi-tenant summary
    # ------------------------------------------------------------------
    print_results(
        results,
        title="MULTI-TENANT ALARMS WORKFLOW SUMMARY",
        resource_name="alarms",
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except FusionApiError as exc:
        print(f"API Notice: {exc}")
