# Firewall Configuration Export/Import Guide

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Complete guide to exporting and importing Sophos Firewall configurations using the declarative **`fusion-api`** SDK (`FusionClient`, `AsyncFusionClient`, `Firewall`, `Tenancy`, and transfer helpers in `fusion_api.transfers`).

---

## Features

- **Declarative Endpoints:** Uses `Firewall.FIREWALLS`, `Firewall.CONFIG_EXPORT`, `Firewall.CONFIG_IMPORT`, `Firewall.CONFIG_IMPORT_UPLOAD_COMPLETE`, and `Firewall.CONFIG_TRANSACTION` directly via `get()` / `post()`.
- **Full & Partial Export:** Export complete configurations or restrict to selected entity types from [`entity_type.txt`](./entity_type.txt).
- **Resilient Transaction Polling:** Poll export/import status with `poll_transaction` / `async_poll_transaction` (exponential backoff, jitter, and transient retry handling).
- **Pre-Signed Transfer Helpers:** Stream `.tar` downloads (`download_file` / `async_download_file`) and S3 uploads (`upload_file` / `async_upload_file` + `S3_TAR_UPLOAD_HEADERS`) without leaking Sophos Bearer tokens to pre-signed URLs.
- **Native `asyncio.TaskGroup` Concurrency:** Scale across many firewalls or partner tenants safely with `AsyncFusionClient`, `asyncio.Semaphore`, and `ContextVar`-isolated `select_tenant(...)`.

---

## Notebooks in This Suite

| Notebook | Scope | Style |
|---|---|---|
| [`firewall_export_simple_tenant.ipynb`](./firewall_export_simple_tenant.ipynb) | Single tenant | Minimal 5-step synchronous walkthrough (`FusionClient`, `poll_transaction`, `download_file` + 900s retry) |
| [`firewall_export_tenant_async.ipynb`](./firewall_export_tenant_async.ipynb) | Single tenant | Native `AsyncFusionClient` + `asyncio.TaskGroup` + `Semaphore`, full/partial export, 900s download retry |
| [`firewall_export_partner_async.ipynb`](./firewall_export_partner_async.ipynb) | Partner / multi-tenant | Native `AsyncFusionClient` + `TaskGroup` + `select_tenant`, CSV/API tenant discovery, per-tenant `output/` folders |
| [`firewall_import.ipynb`](../firewall_import/firewall_import.ipynb) | Single tenant import | Upload `.tar` archive with `upload_file` + `S3_TAR_UPLOAD_HEADERS`, complete import, poll status |

---

## End-to-End Export Workflow (Synchronous)

### 1. Initialize Client & Select Tenant Context (Partner/Organization Profiles)

```python
from fusion_api import Firewall, FusionClient, Tenancy, download_file, poll_transaction
from utils_api import find_credentials_file

client = FusionClient(config_path=find_credentials_file(), profile="tenant")

# For partner/organization profiles, discover and select a tenant:
# partner_client = FusionClient(config_path=find_credentials_file(), profile="partner")
# tenants = partner_client.get(Tenancy.TENANTS).get("items", [])
# partner_client.select_tenant(tenants[0]["id"], tenants[0]["apiHost"])
```

### 2. List & Filter Firewalls

Skip HA `auxiliary` cluster members so exports run only on `standalone` or `primary` nodes:

```python
firewalls = client.get(Firewall.FIREWALLS).get("items", [])
target_firewalls = [fw for fw in firewalls if (fw.get("cluster") or {}).get("status") != "auxiliary"]
```

### 3. Initiate Full or Partial Export

```python
fw_id = target_firewalls[0]["id"]

# Full export
full_resp = client.post(Firewall.CONFIG_EXPORT, id=fw_id, data={"fullExport": True})
transaction_id = full_resp["transactionId"]

# Or partial export using entity names from entity_type.txt
partial_resp = client.post(
    Firewall.CONFIG_EXPORT,
    id=fw_id,
    data={
        "fullExport": False,
        "exportEntities": ["FirewallRule", "NATRule", "IPHost"],
        "includeDependency": False,
    },
)
```

### 4. Poll Export Transaction

```python
tx = poll_transaction(
    client,
    Firewall.CONFIG_TRANSACTION,
    id=transaction_id,
    timeout=900,
)

response = tx.get("response", {})
download_url = response["url"]
expected_size = response.get("file_size")
expected_md5 = response.get("md5_checksum")
```

### 5. Download Export Archive (with 900s Availability Retry)

Sophos pre-signed export URLs can briefly return HTTP `404` right after transaction completion while storage propagates. Retry periodically up to `900` seconds on `404` / `429` / `5xx` or transient network errors:

```python
import time
from pathlib import Path
import httpx

RETRYABLE = {404, 429, 500, 502, 503, 504}
output_path = Path("output") / f"{fw_id}.tar"
deadline = time.monotonic() + 900

while True:
    try:
        result = download_file(download_url, output_path)
        if output_path.is_file() and output_path.stat().st_size > 0:
            break
        output_path.unlink(missing_ok=True)
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code not in RETRYABLE or time.monotonic() >= deadline:
            raise
    except httpx.RequestError:
        if time.monotonic() >= deadline:
            raise
    time.sleep(15)
```

---

## End-to-End Import Workflow

See [`firewall_import.ipynb`](../firewall_import/firewall_import.ipynb) for the complete interactive walkthrough.

```python
from pathlib import Path
from fusion_api import Firewall, FusionClient, S3_TAR_UPLOAD_HEADERS, poll_transaction, upload_file
from utils_api import find_credentials_file

tar_path = Path("test.tar").resolve()

with FusionClient(config_path=find_credentials_file(), profile="tenant") as client:
    # 1. Initiate import session -> returns transactionId and pre-signed S3 upload URL
    init_resp = client.post(Firewall.CONFIG_IMPORT)
    tx_id = init_resp["transactionId"]

    # 2. Stream archive to pre-signed URL (computes MD5 checksum & byte size automatically)
    upload_info = upload_file(init_resp["url"], tar_path, headers=S3_TAR_UPLOAD_HEADERS)

    # 3. Notify Sophos Fusion that upload is complete and target firewall IDs
    client.post(
        Firewall.CONFIG_IMPORT_UPLOAD_COMPLETE,
        id={"transactionId": tx_id},
        data={
            "firewallIds": [fw_id],
            "checksumMd5": upload_info["checksum_md5"],
            "fileSizeBytes": upload_info["file_size"],
            "performPartialImport": True,
        },
    )

    # 4. Poll until import finishes
    final_tx = poll_transaction(
        client,
        Firewall.CONFIG_TRANSACTION,
        id={"transactionId": tx_id},
        timeout=300.0,
    )
```

---

## High-Concurrency Async Pattern (`asyncio.TaskGroup` + `Semaphore`)

Both [`firewall_export_tenant_async.ipynb`](./firewall_export_tenant_async.ipynb) and [`firewall_export_partner_async.ipynb`](./firewall_export_partner_async.ipynb) execute all I/O natively on one event loop using `AsyncFusionClient`:

```python
import asyncio
from fusion_api import AsyncFusionClient, Firewall, async_download_file, async_poll_transaction


async def export_one(client: AsyncFusionClient, fw: dict, sem: asyncio.Semaphore) -> dict:
    fw_id = fw["id"]
    try:
        async with sem:
            init_resp = await client.post(Firewall.CONFIG_EXPORT, id=fw_id, data={"fullExport": True})
            tx = await async_poll_transaction(
                client, Firewall.CONFIG_TRANSACTION, id=init_resp["transactionId"], timeout=900
            )
            url = tx["response"]["url"]
            dl = await async_download_file(url, f"output/{fw_id}.tar")
        return {"fw_id": fw_id, "status": "ok", **dl}
    except Exception as exc:
        return {"fw_id": fw_id, "status": "error", "error": str(exc)}


async def run_batch(config_path: str) -> list[dict]:
    sem = asyncio.Semaphore(8)
    async with AsyncFusionClient(config_path=config_path, profile="tenant") as client:
        firewalls = (await client.get(Firewall.FIREWALLS)).get("items", [])
        async with asyncio.TaskGroup() as tg:
            tasks = [tg.create_task(export_one(client, fw, sem)) for fw in firewalls]
        return [t.result() for t in tasks]
```

For partner multi-tenant execution, wrap each per-tenant API call inside `async with client.select_tenant(tenant_id, api_host):`. Because `AsyncFusionClient` stores tenant context in `contextvars.ContextVar`, concurrent `TaskGroup` tasks never overwrite one another's `tenant_id` or `api_host`.

---

## API Reference & Payload Shapes

### Export Transaction Response (`GET Firewall.CONFIG_TRANSACTION`)

```json
{
  "id": "transaction-uuid",
  "status": "finished",
  "type": "export",
  "response": {
    "firewallId": "firewall-uuid",
    "url": "https://s3.amazonaws.com/...?X-Amz-Signature=...",
    "file_size": 2457600,
    "md5_checksum": "5d41402abc4b2a76b9719d911017c592",
    "expiresAt": "2026-11-26T16:00:00Z",
    "statusmessage": "Export completed successfully"
  }
}
```

### Status Values

- **In Progress:** `pending`, `started` (handled automatically by `poll_transaction` / `async_poll_transaction`)
- **Terminal Success:** `finished`, `succeeded`, `completed`
- **Terminal Failure:** `failed`, `cancelled`, `error`, `timedout`

### Partial Export Entities

See [`entity_type.txt`](./entity_type.txt) in this directory for the full list of supported SFOS entity names (such as `FirewallRule`, `NATRule`, `IPHost`, `FQDNHost`, `WebFilterPolicy`, `VPNIPSecConnection`).

---

## Troubleshooting & Best Practices

- **Missing archive right after transaction finishes:** Use a retry loop on `HTTP 404` / `429` / `5xx` (up to `900s`, 15s interval), as implemented in all 3 export notebooks.
- **Pre-signed URL expiration:** Always download promptly after polling completes and verify downloaded byte counts and `md5_checksum` before archiving or importing.
- **Upload header & checksum mismatch:** Always upload `.tar` archives with `headers=S3_TAR_UPLOAD_HEADERS` and pass the exact `checksum_md5` and `file_size` returned by `upload_file(...)` to `Firewall.CONFIG_IMPORT_UPLOAD_COMPLETE`.
- **Cluster members:** Filter out `auxiliary` cluster members (`(fw.get("cluster") or {}).get("status") != "auxiliary"`) so exports target only `standalone` and `primary` appliances.
- **Credential security:** Never commit `.credentials/config.ini`, `.credentials/mss_fw_tenants.csv`, or exported `.tar` archives in `output/`.
