# Firewall Management Notebooks

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Firewall inventory, actions, configuration export/import, MDR Threat Feed operations, and firmware upgrade workflows using `fusion-api` and `fusion_api.transfers`.

---

## 📁 Notebooks

### Configuration Export & Import (`firewall_export/` & `firewall_import/`)
- [**`firewall_export/firewall_export_simple_tenant.ipynb`**](firewall_export/firewall_export_simple_tenant.ipynb) — Minimal synchronous single-tenant firewall export (with 900s download retry)
- [**`firewall_export/firewall_export_tenant_async.ipynb`**](firewall_export/firewall_export_tenant_async.ipynb) — Single-tenant async export (`AsyncFusionClient` + `asyncio.TaskGroup`, full & partial export)
- [**`firewall_export/firewall_export_partner_async.ipynb`**](firewall_export/firewall_export_partner_async.ipynb) — Partner multi-tenant async export (`AsyncFusionClient` + `TaskGroup`, per-tenant `output/` folders)
- [**`firewall_import/firewall_import.ipynb`**](firewall_import/firewall_import.ipynb) — Configuration import from `test.tar` using `upload_file` and `poll_transaction`
- [**`firewall_export/firewall_export_import_guide.md`**](firewall_export/firewall_export_import_guide.md) — Detailed guide for firewall export and import operations

### Firmware Upgrades (`firewall_upgrade/`)
- [**`firewall_upgrade/firewall_upgrade_how_to.ipynb`**](firewall_upgrade/firewall_upgrade_how_to.ipynb) — **Start here:** step-by-step guide for one tenant and for partner/organization (check, report, upgrade)
- [**`firewall_upgrade/firewall_upgrade_information.ipynb`**](firewall_upgrade/firewall_upgrade_information.ipynb) — API walkthrough: upgrade check, cluster grouping, CSV export, single-tenant check
- [**`firewall_upgrade/firewall_upgrade_firmware_version.ipynb`**](firewall_upgrade/firewall_upgrade_firmware_version.ipynb) — Partner-wide upgrade report (console, TXT and HTML)
- [**`firewall_upgrade/firewall_upgrade_jinja2.ipynb`**](firewall_upgrade/firewall_upgrade_jinja2.ipynb) — Template-based (Jinja2) HTML upgrade report

### Operations & MDR Threat Feed (`firewall_mdr_management/`)
- [**`firewall_actions.ipynb`**](firewall_actions.ipynb) — Perform firewall management actions
- [**`firewall_mdr_management/firewall_mdr_operations_transfers.ipynb`**](firewall_mdr_management/firewall_mdr_operations_transfers.ipynb) — MDR Threat Feed management using `poll_transaction`
- [**`firewall_mdr_management/firewall_mdr_operations.ipynb`**](firewall_mdr_management/firewall_mdr_operations.ipynb) — Legacy MDR indicator management example

---

## 🚀 Quick Start

### Export Firewall Configuration
```python
from fusion_api import Firewall, FusionClient, download_file, poll_transaction

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    tx = client.post(Firewall.CONFIG_EXPORT, id={"firewallId": fw_id}, data={"fullExport": True})
    result = poll_transaction(client, Firewall.CONFIG_TRANSACTION, id={"transactionId": tx["id"]})
    download_file(result["response"]["downloadUrl"], f"exports/{fw_id}.tar")
```

### Import Firewall Configuration
```python
from fusion_api import S3_TAR_UPLOAD_HEADERS, Firewall, FusionClient, poll_transaction, upload_file

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    init_resp = client.post(Firewall.CONFIG_IMPORT)
    upload_info = upload_file(init_resp["url"], "test.tar", headers=S3_TAR_UPLOAD_HEADERS)
    client.post(
        Firewall.CONFIG_IMPORT_UPLOAD_COMPLETE,
        id={"transactionId": init_resp["transactionId"]},
        data={
            "firewallIds": [fw_id],
            "checksumMd5": upload_info["checksum_md5"],
            "fileSizeBytes": upload_info["file_size"],
        },
    )
    poll_transaction(client, Firewall.CONFIG_TRANSACTION, id={"transactionId": init_resp["transactionId"]})
```
