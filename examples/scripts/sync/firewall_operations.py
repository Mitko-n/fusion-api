#!/usr/bin/env python3
"""Firewall Management API Operations Example (Synchronous).

Demonstrates:
- Listing managed firewalls via Firewall.FIREWALLS
- Reading firewall groups via Firewall.GROUPS
- Reading firmware versions and upgrade status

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

from fusion_api import Firewall, FusionApiError, FusionClient


def main() -> None:
    """Run firewall management operations."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Firewall Operations ===\n")

    with FusionClient(config_path=config_path, profile="tenant") as client:
        # 1. Read Firewalls collection
        print("1. Reading firewalls inventory...")
        try:
            firewalls_resp = client.get(Firewall.FIREWALLS, params={"pageSize": 20})
            firewalls = firewalls_resp.get("items", []) if isinstance(firewalls_resp, dict) else []
            print(f"✓ Retrieved {len(firewalls)} firewalls.")
            if firewalls:
                print_data(firewalls, title="Firewalls")

                first_fw_id = firewalls[0]["id"]
                print(f"\n2. Reading single firewall detail: {first_fw_id}...")
                fw_detail = client.get(Firewall.FIREWALLS, id=first_fw_id)
                print(f"✓ Name: {fw_detail.get('name')}")
                print(f"✓ Serial: {fw_detail.get('serialNumber')}")
                print(f"✓ Status: {fw_detail.get('status')}")
                print(f"✓ Firmware: {fw_detail.get('firmwareVersion')}")
        except FusionApiError as exc:
            print(f"  Notice querying firewalls: {exc.message} (status: {exc.status_code})")

        # 2. Read Firewall Groups
        print("\n3. Reading firewall groups...")
        try:
            groups_resp = client.get(Firewall.GROUPS)
            groups = groups_resp.get("items", []) if isinstance(groups_resp, dict) else []
            print(f"✓ Retrieved {len(groups)} firewall groups.")
            if groups:
                print_data(groups, title="Firewall Groups")
        except FusionApiError as exc:
            print(f"  Notice querying firewall groups: {exc.message} (status: {exc.status_code})")

        # 3. Read Firmware Versions
        print("\n4. Reading available firmware versions...")
        try:
            firmware_resp = client.get(Firewall.FIRMWARE_VERSIONS)
            firmware_items = firmware_resp.get("items", []) if isinstance(firmware_resp, dict) else []
            print(f"✓ Retrieved {len(firmware_items)} firmware version entries.")
        except FusionApiError as exc:
            print(f"  Notice querying firmware versions: {exc.message} (status: {exc.status_code})")

    print("\n=== Firewall Operations Completed ===")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
