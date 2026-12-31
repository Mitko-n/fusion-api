#!/usr/bin/env python3
"""DNS Protection API Example (Synchronous).

Demonstrates:
- Reading DNS protection locations and policies via DnsProtection StrEnum
- Reading internal domains configuration
- Inspecting DNS protection details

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

from fusion_api import DnsProtection, FusionApiError, FusionClient


def main() -> None:
    """Run DNS protection API operations."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - DNS Protection ===\n")

    with FusionClient(config_path=config_path, profile="tenant") as client:
        # 1. Read DNS locations
        print("1. Reading DNS Protection locations...")
        try:
            locations_resp = client.get(DnsProtection.LOCATIONS)
            items = locations_resp.get("items", []) if isinstance(locations_resp, dict) else []
            print(f"✓ Retrieved {len(items)} DNS locations.")
            if items:
                print_data(items, title="Locations")
        except FusionApiError as exc:
            print(f"  Notice querying locations: {exc.message} (status: {exc.status_code})")

        # 2. Read DNS policies
        print("\n2. Reading DNS Protection policies...")
        try:
            policies_resp = client.get(DnsProtection.POLICIES)
            items = policies_resp.get("items", []) if isinstance(policies_resp, dict) else []
            print(f"✓ Retrieved {len(items)} DNS policies.")
            if items:
                print_data(items, title="DNS Policies")
        except FusionApiError as exc:
            print(f"  Notice querying policies: {exc.message} (status: {exc.status_code})")

        # 3. Read internal domains
        print("\n3. Reading Internal Domains...")
        try:
            domains_resp = client.get(DnsProtection.INTERNAL_DOMAINS)
            items = domains_resp.get("items", []) if isinstance(domains_resp, dict) else []
            print(f"✓ Retrieved {len(items)} internal domains.")
        except FusionApiError as exc:
            print(f"  Notice querying internal domains: {exc.message} (status: {exc.status_code})")

    print("\n=== DNS Protection Example Completed ===")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
