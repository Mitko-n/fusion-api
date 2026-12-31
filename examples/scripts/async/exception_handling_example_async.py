#!/usr/bin/env python3
"""Exception Handling Example (Asynchronous).

Demonstrates:
- Non-blocking handling of typed exceptions in asyncio tasks
- Handling individual failures and ExceptionGroup (`except*`) with asyncio.TaskGroup()
- Inspecting RateLimitError and NotFoundError in async workflows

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

from utils_api import find_credentials_file

from fusion_api import (
    AsyncFusionClient,
    Endpoint,
    NotFoundError,
)


async def main() -> None:
    """Run async exception handling demo."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Exception Handling (Async) ===\n")

    # 1. Catching NotFoundError in individual coroutine
    async with AsyncFusionClient(config_path=config_path, profile="tenant") as client:
        print("1. Testing 404 NotFoundError handling with non-existent UUID...")
        try:
            await client.get(Endpoint.ENDPOINTS, id="00000000-0000-0000-0000-000000000000")
        except NotFoundError as exc:
            print(f"✓ Successfully caught NotFoundError: {exc.message} (status: {exc.status_code})")

        # 2. Resilient concurrent task execution with TaskGroup (per-task containment)
        print("\n2. Executing concurrent tasks with partial failure containment...")

        async def _safe_call(coro):
            """Execute an async SDK call and handle expected API errors."""
            try:
                return await coro
            except Exception as exc:
                return exc

        async with asyncio.TaskGroup() as tg:
            task_good = tg.create_task(_safe_call(client.get(Endpoint.ENDPOINTS, params={"pageSize": 5})))
            task_bad = tg.create_task(_safe_call(client.get(Endpoint.ENDPOINTS, id="invalid-id-xyz")))

        results = [task_good.result(), task_bad.result()]

        # Check results
        if isinstance(results[0], Exception):
            print(f"Task 1 failed: {results[0]}")
        else:
            items = results[0].get("items", []) if isinstance(results[0], dict) else []
            print(f"✓ Task 1 (valid collection) succeeded with {len(items)} items.")

        if isinstance(results[1], NotFoundError):
            print(f"✓ Task 2 (invalid ID) caught expected NotFoundError: {results[1].message}")
        elif isinstance(results[1], Exception):
            print(f"✓ Task 2 caught expected exception: {results[1]}")

        # 3. Structured concurrency ExceptionGroup handling with `except*`
        print("\n3. Demonstrating TaskGroup ExceptionGroup handling with except*...")
        try:
            async with asyncio.TaskGroup() as tg:
                tg.create_task(client.get(Endpoint.ENDPOINTS, params={"pageSize": 5}))
                tg.create_task(client.get(Endpoint.ENDPOINTS, id="invalid-id-xyz"))
        except* NotFoundError as eg:
            print(f"✓ Caught NotFoundError group ({len(eg.exceptions)} error(s)): {eg.exceptions[0].message}")

    print("\n=== Async Exception Handling Completed ===")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
