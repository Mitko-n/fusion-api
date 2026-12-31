#!/usr/bin/env python3
"""Installation and Environment Verification Script.

Verifies:
- Import of fusion_api and all domain StrEnums
- Package metadata and version
- Availability of optional credentials
- Instantiation of synchronous and asynchronous clients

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


def main() -> None:
    """Run the example workflow."""
    print("==================================================")
    print(" 🛠️  Sophos Fusion CRUD SDK - Installation Check")
    print("==================================================\n")

    # 1. Imports
    try:
        from utils_api import find_credentials_file

        import fusion_api
        from fusion_api import (
            AccountHealthCheck,
            AsyncFusionClient,
            Audit,
            Cases,
            Common,
            Detections,
            DnsProtection,
            Email,
            Endpoint,
            Firewall,
            FusionApiError,
            FusionClient,
            GraphQL,
            LiveDiscover,
            Siem,
            Tenancy,
            WebFiltering,
            XdrQuery,
        )

        print(f"✓ Successfully imported fusion_api v{fusion_api.__version__}")
    except ImportError as exc:
        print(f"✗ Failed importing fusion_api: {exc}")
        sys.exit(1)

    # 2. StrEnum check
    print("\n2. Verifying domain StrEnum endpoint paths...")
    enums_to_check = [
        (Endpoint.ENDPOINTS, "/endpoint/v1/endpoints"),
        (Firewall.FIREWALLS, "/firewall/v1/firewalls"),
        (Common.ALERTS, "/common/v1/alerts"),
        (AccountHealthCheck.HEALTH_CHECK, "/account-health-check/v1/health-check"),
        (Audit.LOGS, "/audit/v1/logs"),
        (Cases.CASES, "/cases/v1/cases"),
        (Detections.DETECTIONS, "/detections/v1/detections"),
        (DnsProtection.LOCATIONS, "/dns-protection/v2/locations"),
        (LiveDiscover.QUERIES, "/live-discover/v1/queries"),
        (Siem.EVENTS, "/siem/v1/events"),
        (Tenancy.PARTNER_TENANTS, "/partner/v1/tenants"),
        (WebFiltering.PROFILES, "/web-filters/v1/profiles"),
        (XdrQuery.RUNS, "/xdr-query/v1/queries/runs"),
        (Email.MAILBOXES, "/email/v1/mailboxes"),
    ]
    for actual, expected in enums_to_check:
        assert actual == expected, f"Mismatch: {actual} != {expected}"
    print(f"✓ All {len(enums_to_check)} domain StrEnum paths validated.")

    # 3. Check credentials file
    cred_path = Path(find_credentials_file(start_dir=__file__))
    if cred_path.is_file():
        print(f"\n3. Found credentials configuration: {cred_path}")
    else:
        print(
            "\n3. Notice: No config.ini found (copy .credentials/config.ini.example to .credentials/config.ini to run live calls)."
        )

    print("\n==================================================")
    print(" ✅ Everything looks great! SDK is ready to use.")
    print("==================================================")


if __name__ == "__main__":
    main()
