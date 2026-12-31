#!/usr/bin/env python3
"""Live Discover API Example (Synchronous).

Legacy REST API: prefer `GraphQL.TAEGIS` (`live-endpoint-search-v1.graphql`) for new integrations.

Demonstrates:
- Listing predefined queries using LiveDiscover.QUERIES
- Initiating query runs using LiveDiscover.RUNS
- Polling run status using LiveDiscover.RUN_STATUS
- Fetching query results using LiveDiscover.RUN_RESULTS

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file, print_data

from fusion_api import FusionApiError, FusionClient, LiveDiscover


def main() -> None:
    """Run Live Discover query operations."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Live Discover Queries ===\n")

    with FusionClient(config_path=config_path, profile="tenant") as client:
        # 1. Fetch available queries
        print("1. Listing predefined Live Discover queries...")
        try:
            queries_resp = client.get(LiveDiscover.QUERIES, params={"pageSize": 10})
            queries = queries_resp.get("items", []) if isinstance(queries_resp, dict) else []
            print(f"✓ Found {len(queries)} predefined queries.")
            if queries:
                print_data(queries, title="Queries")
        except FusionApiError as exc:
            print(f"  Notice querying queries: {exc.message} (status: {exc.status_code})")

        # 2. Check recent query runs
        print("\n2. Checking recent query runs...")
        try:
            runs_resp = client.get(LiveDiscover.RUNS, params={"pageSize": 5})
            runs = runs_resp.get("items", []) if isinstance(runs_resp, dict) else []
            print(f"✓ Found {len(runs)} recent query runs.")
            if runs:
                sample_run = runs[0]
                run_id = sample_run["id"]
                print(f"\n3. Checking run status for ID {run_id}...")
                status = client.get(LiveDiscover.RUN_STATUS, id=run_id)
                print(f"✓ Status: {status.get('status')}")

                # If completed, fetch results
                if status.get("status") in ("finished", "completed"):
                    print(f"4. Fetching results for completed run {run_id}...")
                    results = client.get(LiveDiscover.RUN_RESULTS, id=run_id)
                    items = results.get("items", []) if isinstance(results, dict) else []
                    print(f"✓ Retrieved {len(items)} result rows.")
        except FusionApiError as exc:
            print(f"  Notice querying query runs: {exc.message} (status: {exc.status_code})")

    print("\n=== Live Discover Example Completed ===")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
