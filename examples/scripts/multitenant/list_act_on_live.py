#!/usr/bin/env python3
"""Concurrent Multi-Tenant Batch Action Workflow using `fusion_api.multitenant`.

Demonstrates:
- Loading target tenants from `.credentials/mss_fw_tenants.csv` via `load_tenants`
- Reading alerts and executing live alert acknowledgment across tenants via `process_all_tenants`
  (use `list_only.py` for read-only listing)
- Printing a structured per-tenant summary with `print_results`

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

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

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("multitenant-act")


async def list_alerts(client: Any, *, page_size: int = 5, product: list[str] | None = None) -> list[JSONDict]:
    """Fetch alerts for the currently selected tenant."""
    params: dict[str, Any] = {"pageSize": page_size}
    if product:
        params["product"] = product
    resp = await client.get(Common.ALERTS, params=params)
    items = resp.get("items", []) if isinstance(resp, dict) else []
    return cast(list[JSONDict], items)


async def acknowledge_alert(
    client: Any,
    alert: JSONDict,
    *,
    action: str = "acknowledge",
) -> JSONDict:
    """Acknowledge a single alert for the currently selected tenant."""
    aid = str(alert["id"])
    resp = await client.post(Common.ALERT_ACTIONS, id=aid, data={"action": action})
    return cast(JSONDict, resp) if isinstance(resp, dict) else {"id": aid, "result": resp}


async def main() -> None:
    """Run the example workflow."""
    tenants = load_tenants(TENANTS_CSV)
    logger.info("Loaded %d tenants from %s", len(tenants), TENANTS_CSV)

    config_path = find_credentials_file(start_dir=__file__)
    logger.info("Connecting to partner account for concurrent alert listing and action...")

    async with AsyncFusionClient(config_path=config_path, profile="partner") as client:
        scope = client.get_client_type()
        if scope not in ("partner", "organization"):
            logger.warning("Profile '%s' is not partner/organization. Aborting.", scope)
            return

        results = await process_all_tenants(
            cast(Any, client),
            tenants,
            list_resources=list_alerts,
            list_kwargs={"page_size": 5, "product": ["firewall"]},
            act_on_resource=acknowledge_alert,
            act_on_kwargs={"action": "acknowledge"},
            max_concurrent_tenants=MAX_CONCURRENT_TENANTS,
            max_concurrent_act_on=MAX_CONCURRENT_ACTIONS,
        )

    print_results(
        results,
        title="MULTI-TENANT ALERTS (LIST & ACT)",
        resource_name="alerts",
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except FusionApiError as exc:
        print(f"API Notice: {exc}")
