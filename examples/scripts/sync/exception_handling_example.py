#!/usr/bin/env python3
"""Exception Handling Example for Sophos Fusion HTTP API SDK.

Demonstrates:
- Granular handling of typed HTTP errors
- Inspecting RateLimitError with retry_after and status codes
- Inspecting NotFoundError when reading invalid resource IDs
- Robust error logging and fallback behavior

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

from utils_api import find_credentials_file

from fusion_api import (
    AuthenticationError,
    BadRequestError,
    Common,
    Endpoint,
    FusionApiError,
    FusionClient,
    NotFoundError,
    RateLimitError,
)


def main() -> None:
    """Run exception handling demonstrations."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Exception Handling ===\n")

    # 1. Handling Invalid Credentials (AuthenticationError)
    print("1. Demonstrating AuthenticationError handling with invalid secret...")
    try:
        bad_client = FusionClient(client_id="invalid-client-id", client_secret="invalid-secret")
    except AuthenticationError as exc:
        print(f"✓ Caught AuthenticationError as expected: {exc.message} (status: {exc.status_code})")
    except Exception as exc:
        print(f"Caught generic error: {exc}")

    # 2. Using Valid Client for Endpoint Errors
    with FusionClient(config_path=config_path, profile="tenant") as client:
        # Handling NotFoundError (404)
        print("\n2. Demonstrating NotFoundError handling with non-existent ID...")
        try:
            client.get(Endpoint.ENDPOINTS, id="00000000-0000-0000-0000-000000000000")
        except NotFoundError as exc:
            print(f"✓ Caught NotFoundError as expected: {exc.message} (status: {exc.status_code})")
            print(f"  Response body: {exc.response_body}")
        except FusionApiError as exc:
            print(f"Caught API error: {exc.message} (status: {exc.status_code})")

        # Handling RateLimitError (429) simulation
        print("\n3. Demonstrating RateLimitError inspection pattern...")
        sample_429 = RateLimitError("Rate limit reached. Please back off.", retry_after=12.5, status_code=429)
        print(f"  Status code: {sample_429.status_code}")
        print(f"  Retry-After header value: {sample_429.retry_after} seconds")
        print(f"  Is RateLimitError subclass of FusionApiError? {issubclass(RateLimitError, FusionApiError)}")

        # Handling BadRequestError (400)
        print("\n4. Demonstrating BadRequestError handling...")
        try:
            # Querying with invalid query parameter structure
            client.get(Common.ALERTS, params={"severity": "invalid_severity_option_12345"})
        except BadRequestError as exc:
            print(f"✓ Caught BadRequestError as expected: {exc.message} (status: {exc.status_code})")
        except FusionApiError as exc:
            print(f"  Notice: {exc.message} (status: {exc.status_code})")

    print("\n=== Exception Handling Example Completed ===")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
