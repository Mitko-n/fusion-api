#!/usr/bin/env python3
"""Live Discover API Operations (Asynchronous).

Legacy REST API: prefer `GraphQL.TAEGIS` (`live-endpoint-search-v1.graphql`) for new integrations.

Demonstrates:
- Non-blocking listing of Live Discover queries
- Async inspection of query run statuses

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

from utils_api import find_credentials_file, print_data

from fusion_api import AsyncFusionClient, FusionApiError, LiveDiscover


async def main() -> None:
    """Run async Live Discover operations."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Live Discover (Async) ===\n")

    async with AsyncFusionClient(config_path=config_path, profile="tenant") as client:
        print("1. Asynchronously listing predefined Live Discover queries...")
        try:
            resp = await client.get(LiveDiscover.QUERIES, params={"pageSize": 10})
            queries = resp.get("items", []) if isinstance(resp, dict) else []
            print(f"✓ Retrieved {len(queries)} predefined queries.")
            if queries:
                print_data(queries, title="Sample Queries")
        except FusionApiError as exc:
            print(f"  Notice querying queries: {exc.message}")

        print("\n2. Checking recent query runs...")
        try:
            runs_resp = await client.get(LiveDiscover.RUNS, params={"pageSize": 5})
            runs = runs_resp.get("items", []) if isinstance(runs_resp, dict) else []
            print(f"✓ Retrieved {len(runs)} recent query runs.")
        except FusionApiError as exc:
            print(f"  Notice querying runs: {exc.message}")

    print("\n=== Async Live Discover Example Completed ===")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
