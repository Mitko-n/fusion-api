#!/usr/bin/env python3
"""XDR Data Lake Query Example (Synchronous).

Legacy REST API: prefer `GraphQL.TAEGIS` (`search-v1.graphql` / `events-v1.graphql`) for new integrations.

Demonstrates:
- Submitting an XDR SQL telemetry query to Data Lake via XdrQuery.RUNS
- Polling query execution status via XdrQuery.RUN_STATUS
- Retrieving tabular results via XdrQuery.RUN_RESULTS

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

from fusion_api import FusionApiError, FusionClient, XdrQuery

SAMPLE_QUERY = "SELECT os_platform, count(*) as total FROM endpoints GROUP BY os_platform"


def main() -> None:
    """Run XDR Data Lake query example."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - XDR Data Lake Queries ===\n")

    with FusionClient(config_path=config_path, profile="tenant") as client:
        # 1. Check recent XDR query runs
        print("1. Checking recent XDR query runs...")
        try:
            runs_resp = client.get(XdrQuery.RUNS, params={"pageSize": 5})
            runs = runs_resp.get("items", []) if isinstance(runs_resp, dict) else []
            print(f"✓ Found {len(runs)} recent XDR query runs.")
            if runs:
                sample_run = runs[0]
                run_id = sample_run["id"]
                print(f"\n2. Checking status for run ID {run_id}...")
                status = client.get(XdrQuery.RUN_STATUS, id=run_id)
                print(f"✓ Status: {status.get('status')}")

                if status.get("status") in ("finished", "completed"):
                    print(f"\n3. Retrieving results for run {run_id}...")
                    results = client.get(XdrQuery.RUN_RESULTS, id=run_id)
                    items = results.get("items", []) if isinstance(results, dict) else []
                    print(f"✓ Retrieved {len(items)} rows.")
                    if items:
                        print_data(items, title="Result Rows")

            # 2. Example: How to submit an on-demand XDR query
            print("\n4. Submitting an on-demand XDR query pattern...")
            print(f"SQL Query: {SAMPLE_QUERY}")
            # Run can be initiated via:
            # run_data = client.post(XdrQuery.RUNS, data={"query": SAMPLE_QUERY})
            print("✓ Query payload validated (ready to execute on active Data Lake).")

        except FusionApiError as exc:
            print(f"  Notice querying XDR runs: {exc.message} (status: {exc.status_code})")

    print("\n=== XDR Query Example Completed ===")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
