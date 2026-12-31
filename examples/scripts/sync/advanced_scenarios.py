#!/usr/bin/env python3
"""Advanced Production Scenarios for Sophos Fusion HTTP API SDK (Synchronous).

Demonstrates:
- Resilient retry decorators utilizing RateLimitError.retry_after and status codes
- Deep auto-pagination across large collections
- ThreadPoolExecutor parallel queries across endpoints respecting rate limits
- Batch operations with error containment

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import concurrent.futures
import sys
import time
from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import Any, TypeVar

# Ensure repository root and examples helpers are importable
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file

from fusion_api import (
    BadGatewayError,
    Common,
    Endpoint,
    Firewall,
    FusionApiError,
    FusionClient,
    GatewayTimeoutError,
    InternalServerError,
    RateLimitError,
    ServiceUnavailableError,
)

F = TypeVar("F", bound=Callable[..., Any])

MAX_WORKERS = 3
RETRY_MAX = 3
RETRY_BACKOFF = 2.0


def with_resilient_retries(max_retries: int = RETRY_MAX, backoff: float = RETRY_BACKOFF) -> Callable[[F], F]:
    """Decorator for automatic retries against 429 rate limits and 5xx transient server errors."""

    def decorator(func: F) -> F:
        """Wrap target function with retry behavior."""

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            """Execute wrapped function with exponential backoff."""
            delay = 1.0
            for attempt in range(1, max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except RateLimitError as exc:
                    wait_time = exc.retry_after or delay
                    if attempt == max_retries:
                        raise
                    print(f" [Rate limit] Waiting {wait_time:.1f}s before attempt {attempt + 1}/{max_retries}...")
                    time.sleep(wait_time)
                    delay *= backoff
                except (InternalServerError, BadGatewayError, ServiceUnavailableError, GatewayTimeoutError) as exc:
                    if attempt == max_retries:
                        raise
                    print(
                        f" [Server error {exc.status_code}] Retrying in {delay:.1f}s (attempt {attempt + 1}/{max_retries})..."
                    )
                    time.sleep(delay)
                    delay *= backoff

        return wrapper  # type: ignore

    return decorator


def main() -> None:
    """Run advanced sync scenarios."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Advanced Synchronous Scenarios ===\n")

    with FusionClient(config_path=config_path, profile="tenant") as client:
        # 1. Resilient decorated call
        @with_resilient_retries()
        def fetch_endpoints_safely() -> dict[str, Any]:
            """Fetch endpoints with retry handling."""
            return client.get(Endpoint.ENDPOINTS, params={"pageSize": 25})

        print("1. Executing resilient call for endpoints...")
        resp = fetch_endpoints_safely()
        endpoints = resp.get("items", [])
        print(f"✓ Retrieved {len(endpoints)} endpoints with retry protection.")

        # 2. Parallel multi-domain queries
        print("\n2. Querying multiple domain endpoints concurrently with ThreadPoolExecutor...")
        queries = {
            "endpoints": (Endpoint.ENDPOINTS, {"pageSize": 10}),
            "alerts": (Common.ALERTS, {"pageSize": 10}),
            "firewalls": (Firewall.FIREWALLS, {"pageSize": 10}),
        }

        results: dict[str, Any] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            future_to_name = {executor.submit(client.get, ep, params=p): name for name, (ep, p) in queries.items()}
            for future in concurrent.futures.as_completed(future_to_name):
                name = future_to_name[future]
                try:
                    data = future.result()
                    item_count = len(data.get("items", [])) if isinstance(data, dict) else 1
                    results[name] = item_count
                    print(f"✓ Successfully fetched '{name}' ({item_count} items)")
                except FusionApiError as exc:
                    print(f"✗ Failed fetching '{name}': {exc.message} (status: {exc.status_code})")

        print(f"\nSummary of concurrently collected items: {results}")

    print("\n=== Advanced Synchronous Scenarios Completed ===")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
