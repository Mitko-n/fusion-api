#!/usr/bin/env python3
"""Advanced Production Scenarios (Asynchronous).

Demonstrates:
- Non-blocking resilient retry wrapper using asyncio.sleep and RateLimitError.retry_after
- Concurrency limiting via asyncio.Semaphore
- High-throughput batch processing of items
- Graceful error containment across concurrent coroutines

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import asyncio
import sys
from collections.abc import Callable, Coroutine
from functools import wraps
from pathlib import Path
from typing import Any, TypeVar

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file

from fusion_api import (
    AsyncFusionClient,
    BadGatewayError,
    Endpoint,
    FusionApiError,
    GatewayTimeoutError,
    InternalServerError,
    RateLimitError,
    ServiceUnavailableError,
)

T = TypeVar("T")


def async_with_retries(max_retries: int = 3, backoff: float = 2.0) -> Callable[..., Any]:
    """Async retry decorator for rate limits (429) and transient 5xx server errors."""

    def decorator(func: Callable[..., Coroutine[Any, Any, T]]) -> Callable[..., Coroutine[Any, Any, T]]:
        """Wrap target function with retry behavior."""

        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> T:
            """Execute wrapped function with exponential backoff."""
            delay = 1.0
            for attempt in range(1, max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except RateLimitError as exc:
                    wait_time = exc.retry_after or delay
                    if attempt == max_retries:
                        raise
                    print(f" [Rate limit] Waiting {wait_time:.1f}s before attempt {attempt + 1}/{max_retries}...")
                    await asyncio.sleep(wait_time)
                    delay *= backoff
                except (InternalServerError, BadGatewayError, ServiceUnavailableError, GatewayTimeoutError) as exc:
                    if attempt == max_retries:
                        raise
                    print(
                        f" [Server {exc.status_code}] Retrying in {delay:.1f}s (attempt {attempt + 1}/{max_retries})..."
                    )
                    await asyncio.sleep(delay)
                    delay *= backoff
            raise RuntimeError("Exceeded max retries")

        return wrapper

    return decorator


async def main() -> None:
    """Run advanced async operations."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Advanced Asynchronous Scenarios ===\n")

    async with AsyncFusionClient(config_path=config_path, profile="tenant") as client:
        # 1. Fetch endpoints using retry decorator
        @async_with_retries()
        async def get_endpoints_safely() -> dict[str, Any]:
            """Fetch endpoints with retry handling."""
            return await client.get(Endpoint.ENDPOINTS, params={"pageSize": 25})

        print("1. Fetching endpoints collection with async retry protection...")
        endpoints_resp = await get_endpoints_safely()
        endpoints = endpoints_resp.get("items", []) if isinstance(endpoints_resp, dict) else []
        print(f"✓ Retrieved {len(endpoints)} endpoints.")

        # 2. Concurrency-throttled detail fetching using asyncio.Semaphore
        sem = asyncio.Semaphore(3)  # Max 3 concurrent requests

        async def fetch_endpoint_detail(ep_id: str) -> dict[str, Any] | None:
            """Fetch details for a single endpoint."""
            async with sem:
                try:
                    return await client.get(Endpoint.ENDPOINTS, id=ep_id)
                except FusionApiError as exc:
                    print(f"  ✗ Error reading {ep_id}: {exc.message}")
                    return None

        if endpoints:
            target_ids = [ep["id"] for ep in endpoints[:5]]
            print(f"\n2. Concurrently fetching details for {len(target_ids)} endpoints (throttled to 3)...")
            async with asyncio.TaskGroup() as tg:
                tasks = [tg.create_task(fetch_endpoint_detail(eid)) for eid in target_ids]
            details = [t.result() for t in tasks]
            valid_details = [d for d in details if d is not None]
            print(f"✓ Successfully processed {len(valid_details)} endpoint detail payloads concurrently.")

    print("\n=== Advanced Asynchronous Scenarios Completed ===")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
