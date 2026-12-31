#!/usr/bin/env python3
"""Bulk Tagging Endpoints Example (Synchronous).

Demonstrates:
- Reading endpoint collections via client.get(Endpoint.ENDPOINTS)
- Applying tags or updating endpoint settings via client.patch()
- Simulating or processing CSV tag assignments safely

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file, read_csv_to_list_of_dict

from fusion_api import Endpoint, FusionClient

SAMPLE_CSV_DATA = """hostname,tags
srv,Production;Database;Tier1
Test-One,Staging;Windows10
Dev-Box,Development;Experimental
"""


def main() -> None:
    """Run bulk tagging demonstration."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Bulk Endpoint Tagging ===\n")

    with FusionClient(config_path=config_path, profile="tenant") as client:
        # 1. Fetch existing endpoints to build hostname -> id map
        print("1. Fetching endpoint inventory...")
        endpoints_resp = client.get(Endpoint.ENDPOINTS, params={"pageSize": 50})
        endpoints = endpoints_resp.get("items", [])
        host_to_endpoint = {ep.get("hostname", "").lower(): ep for ep in endpoints if ep.get("hostname")}
        print(f"✓ Inventory loaded: {len(host_to_endpoint)} named endpoints found.")

        # 2. Parse CSV input
        print("\n2. Processing CSV tag mappings...")
        rows = read_csv_to_list_of_dict(io.StringIO(SAMPLE_CSV_DATA.strip()))
        for row in rows:
            hostname = row["hostname"].strip()
            tags = [t.strip() for t in row["tags"].split(";") if t.strip()]

            endpoint = host_to_endpoint.get(hostname.lower())
            if not endpoint:
                print(f"  [Skip] Host '{hostname}' not found in current inventory.")
                continue

            ep_id = endpoint["id"]
            current_tags = endpoint.get("tags", [])
            merged_tags = sorted(list(set(current_tags + tags)))

            print(f"  [Update Plan] Host '{hostname}' (ID: {ep_id}): Current={current_tags} -> Target={merged_tags}")

            # Note: Endpoint tag update can be executed via client.patch or settings endpoint:
            # client.patch(Endpoint.ENDPOINTS, id=ep_id, data={"tags": merged_tags})
            print(f"  ✓ Prepared tag payload for '{hostname}' (simulation mode).")

    print("\n=== Bulk Tagging Example Completed ===")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
