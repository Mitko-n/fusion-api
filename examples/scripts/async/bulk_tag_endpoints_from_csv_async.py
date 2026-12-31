#!/usr/bin/env python3
"""Bulk Tagging Endpoints Example (Asynchronous).

Demonstrates:
- Non-blocking batch processing of tag updates
- Semaphore-controlled concurrency
- Clean async error handling

Requirements:
- Valid Sophos Fusion credentials in `.credentials/config.ini`
- `fusion-api` and `utils-api` installed (`pip install -e ".[examples]"`)
"""

from __future__ import annotations

import asyncio
import io
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils_api import find_credentials_file, read_csv_to_list_of_dict

from fusion_api import AsyncFusionClient, Endpoint

SAMPLE_CSV = """hostname,tags
srv,Production;Database;Tier1
Test-One,Staging;Windows10
"""


async def main() -> None:
    """Run async bulk tagging."""
    config_path = find_credentials_file(start_dir=__file__)
    print("=== Sophos Fusion HTTP API - Bulk Endpoint Tagging (Async) ===\n")

    async with AsyncFusionClient(config_path=config_path, profile="tenant") as client:
        # 1. Fetch inventory
        print("1. Loading endpoint inventory...")
        resp = await client.get(Endpoint.ENDPOINTS, params={"pageSize": 50})
        endpoints = resp.get("items", []) if isinstance(resp, dict) else []
        host_map = {ep.get("hostname", "").lower(): ep for ep in endpoints if ep.get("hostname")}
        print(f"✓ Found {len(host_map)} named endpoints.")

        # 2. Concurrently prepare & simulate updates
        sem = asyncio.Semaphore(2)

        async def apply_tag(hostname: str, tags: list[str]) -> None:
            """Apply a tag to a single endpoint within the concurrency semaphore."""
            async with sem:
                ep = host_map.get(hostname.lower())
                if not ep:
                    print(f"  [Skip] Unknown host '{hostname}'")
                    return
                ep_id = ep["id"]
                new_tags = sorted(list(set(ep.get("tags", []) + tags)))
                print(f"  [Simulate Update] {hostname} ({ep_id}) -> {new_tags}")
                # Real update would execute:
                # await client.patch(Endpoint.ENDPOINTS, id=ep_id, data={"tags": new_tags})

        rows = read_csv_to_list_of_dict(io.StringIO(SAMPLE_CSV.strip()))
        async with asyncio.TaskGroup() as tg:
            for row in rows:
                tags = [t.strip() for t in row["tags"].split(";") if t.strip()]
                tg.create_task(apply_tag(row["hostname"].strip(), tags))

    print("\n=== Async Bulk Tagging Completed ===")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"\nExecution notice: {exc}")
