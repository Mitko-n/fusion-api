# Transfers & Transaction Polling Guide (`fusion_api.transfers`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Guide to polling asynchronous Sophos Fusion transactions (`poll_transaction` / `async_poll_transaction` and `poll_until` / `async_poll_until`) and streaming pre-signed S3 file transfers (`upload_file` / `download_file`).

---

## 📌 Available Helpers

All helpers are exported from both `fusion_api` and `fusion_api.transfers`:

| Sync Helper | Async Helper | Purpose |
|---|---|---|
| `poll_transaction` | `async_poll_transaction` | Poll a `StrEnum` transaction/run status endpoint using `FusionClient` / `AsyncFusionClient` |
| `poll_until` | `async_poll_until` | Poll any callable with decorrelated jitter exponential backoff |
| `upload_file` | `async_upload_file` | Stream a local file to a pre-signed URL and compute `checksum_md5` + `file_size` |
| `download_file` | `async_download_file` | Stream a pre-signed URL to local disk without Sophos auth headers |

---

## 🔄 1. Polling Transactions (`poll_transaction` & `async_poll_transaction`)

`poll_transaction` wraps `client.get(...)` inside `poll_until(...)` with decorrelated jitter exponential backoff.

### Key Parameters

| Parameter | Default | Description |
|---|---|---|
| `endpoint` | *Required* | Endpoint `StrEnum` or path string (e.g. `Firewall.CONFIG_TRANSACTION`) |
| `id` | `None` | Resource ID or mapping of named path placeholders (e.g. `{"firewallId": fw_id, "transactionId": tx_id}`) |
| `params` | `None` | Optional query parameters (e.g. `{"fields": "response,finishedAt"}`) |
| `timeout` | `300.0` | Maximum wall-clock seconds before timing out |
| `max_attempts` | `None` | Optional cap on total poll attempts |
| `base` | `1.2` | Initial backoff delay in seconds |
| `cap` | `30.0` | Maximum backoff delay in seconds |
| `jitter` | `True` | Use decorrelated jitter (`random.uniform(base, delay * 3)`); set `False` for fixed `base` |
| `interval` | `None` | Optional fixed/base interval override |
| `done_statuses` | `("finished", "succeeded", "completed")` | Case-insensitive `status` values treated as completed |
| `failed_statuses` | `("failed", "cancelled", "error", "timedout")` | Case-insensitive `status` values that stop polling and return the response |
| `retry_api_errors` | `True` | Retry transient `FusionApiError`s (`AuthenticationError` / `AuthorizationError` always raise immediately) |
| `raise_on_timeout` | `True` | Raise `TimeoutError` on timeout, or return a structured `{"status": "timeout", "ok": False, ...}` dict when `False` |
| `is_done` | `None` | Optional custom predicate `(response) -> bool` overriding `done_statuses` / `failed_statuses` |

---

## 🔥 2. Common Use Cases

### A. Firewall Configuration Export & Download

```python
from fusion_api import Firewall, FusionClient, download_file, poll_transaction

fw_id = "00000000-0000-0000-0000-000000000201"

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    tx = client.post(Firewall.CONFIG_EXPORT, id={"firewallId": fw_id}, data={"fullExport": True})

    result = poll_transaction(
        client,
        Firewall.CONFIG_TRANSACTION,
        id={"transactionId": tx["id"]},
    )

    download_url = result["response"]["downloadUrl"]
    download_info = download_file(download_url, f"exports/{fw_id}.tar")
    print(download_info)
```

### B. Firewall Configuration Import

```python
from pathlib import Path

from fusion_api import (
    S3_TAR_UPLOAD_HEADERS,
    Firewall,
    FusionClient,
    poll_transaction,
    upload_file,
)

fw_id = "00000000-0000-0000-0000-000000000201"
tar_path = Path("firewall-config.tar")

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    init_resp = client.post(Firewall.CONFIG_IMPORT)
    tx_id = init_resp["transactionId"]

    upload_info = upload_file(init_resp["url"], tar_path, headers=S3_TAR_UPLOAD_HEADERS)

    client.post(
        Firewall.CONFIG_IMPORT_UPLOAD_COMPLETE,
        id={"transactionId": tx_id},
        data={
            "firewallIds": [fw_id],
            "checksumMd5": upload_info["checksum_md5"],
            "fileSizeBytes": upload_info["file_size"],
        },
    )

    final_status = poll_transaction(client, Firewall.CONFIG_TRANSACTION, id={"transactionId": tx_id})
    print(final_status["result"])
```

### C. Firewall MDR Threat Feed Transaction

```python
from fusion_api import Firewall, FusionClient, poll_transaction

fw_id = "00000000-0000-0000-0000-000000000201"

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    tx = client.get(Firewall.MDR_THREAT_FEED, id={"firewallId": fw_id})

    status_resp = poll_transaction(
        client,
        Firewall.FIREWALL_TRANSACTION,
        id={"firewallId": fw_id, "transactionId": tx["id"]},
        params={"fields": "response,finishedAt"},
    )
    print(status_resp["result"], status_resp.get("response"))
```

### D. Live Discover & XDR Data Lake Queries

```python
from fusion_api import FusionClient, LiveDiscover, XdrQuery, poll_transaction

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # Live Discover
    ld_run = client.post(LiveDiscover.RUNS, data={"savedQuery": {"queryId": "..."}})
    ld_status = poll_transaction(client, LiveDiscover.RUN_STATUS, id=ld_run["id"])

    # XDR Data Lake
    xdr_run = client.post(XdrQuery.RUNS, data={"adHocQuery": {"template": "SELECT * FROM xdr_data LIMIT 10"}})
    xdr_status = poll_transaction(client, XdrQuery.RUN_STATUS, id=xdr_run["id"])
```

---

## ⚡ 3. Asynchronous Usage (`async_poll_transaction`)

```python
import asyncio
from fusion_api import AsyncFusionClient, Firewall, async_download_file, async_poll_transaction


async def export_firewall(fw_id: str) -> None:
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        tx = await client.post(Firewall.CONFIG_EXPORT, id={"firewallId": fw_id}, data={"fullExport": True})

        result = await async_poll_transaction(
            client,
            Firewall.CONFIG_TRANSACTION,
            id={"transactionId": tx["id"]},
            timeout=300.0,
        )

        await async_download_file(result["response"]["downloadUrl"], f"exports/{fw_id}.tar")


asyncio.run(export_firewall("00000000-0000-0000-0000-000000000201"))
```

---

## 🛡️ 4. Non-Raising Timeout Mode (`raise_on_timeout=False`)

If you prefer a structured status dictionary instead of `TimeoutError` (for example in batch workflows):

```python
result = poll_transaction(
    client,
    Firewall.CONFIG_TRANSACTION,
    id={"transactionId": tx_id},
    timeout=60.0,
    max_attempts=10,
    raise_on_timeout=False,
)

if result.get("status") == "timeout":
    print(f"Timed out after {result['attempts']} attempts (last status: {result['last_status']})")
```
