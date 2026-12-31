#!/usr/bin/env python3
"""XDR Data Lake Telemetry Queries (Asynchronous).

Legacy REST API: prefer `GraphQL.TAEGIS` (`search-v1.graphql` / `events-v1.graphql`) for new integrations.

Demonstrates:
- Non-blocking submission of queries to the XDR Data Lake
- Asynchronous polling of query execution status
- Retrieving tabular results asynchronously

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

from fusion_api import AsyncFusionClient, FusionApiError, XdrQuery


async def main() -> None:
    """Run async XDR Data Lake query example."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - XDR Data Lake (Async) ===\n")

    async with AsyncFusionClient(config_path=config_path, profile="tenant") as client:
        print("1. Asynchronously listing recent XDR query runs...")
        try:
            resp = await client.get(XdrQuery.RUNS, params={"pageSize": 5})
            runs = resp.get("items", []) if isinstance(resp, dict) else []
            print(f"✓ Found {len(runs)} recent query runs.")

            if runs:
                run_id = runs[0]["id"]
                print(f"\n2. Checking status of run {run_id}...")
                status = await client.get(XdrQuery.RUN_STATUS, id=run_id)
                print(f"✓ Run status: {status.get('status')}")

                if status.get("status") in ("finished", "completed"):
                    print(f"3. Fetching results for completed run {run_id}...")
                    results = await client.get(XdrQuery.RUN_RESULTS, id=run_id)
                    items = results.get("items", []) if isinstance(results, dict) else []
                    print(f"✓ Retrieved {len(items)} rows.")
        except FusionApiError as exc:
            print(f"  Notice querying XDR runs: {exc.message}")

    print("\n=== Async XDR Query Example Completed ===")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
