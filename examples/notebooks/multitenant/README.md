# Multi-Tenant Orchestration Notebooks (`fusion_api.multitenant`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Interactive Jupyter notebooks, starter template, and Mermaid architecture guides demonstrating safe asynchronous cross-tenant `LIST -> optional ACT_ON` workflows with `fusion_api.multitenant` and `AsyncFusionClient`.

---

## 📁 Notebooks & Guides

| Artifact | Purpose |
|---|---|
| [**`multitenant_orchestration.ipynb`**](./multitenant_orchestration.ipynb) | Ready-to-run workflow: load `.credentials/mss_fw_tenants.csv`, list firewalls (`Firewall.FIREWALLS`), list `product="firewall"` alerts (`Common.ALERTS`), act only on eligible firewall alerts, and run a timed offline `MockTransport` simulation |
| [**`multitenant_orchestration_guide.md`**](./multitenant_orchestration_guide.md) | Walkthrough & Mermaid diagrams (`asyncio.TaskGroup` / `ContextVar` architecture, async network overlap timeline, safety pipeline) |
| [**`multitenant_template.ipynb`**](./multitenant_template.ipynb) | Reusable copy-and-customize 8-step starter template (CSV or live discovery, `list_resources()`, `act_on_resource()`, read-only listing, live execution, failure audit, and offline harness) |
| [**`multitenant_template_guide.md`**](./multitenant_template_guide.md) | Step-by-step customization guide, rollout & data-flow Mermaid diagrams, and domain adaptation recipes |

---

## 📚 Related Documentation

- [**Multi-Tenant Partner & Organization Guide**](../../../docs/getting_started/multitenant.md)
- [**Tenant CSV Template**](../../../.credentials/tenants.csv.example)
- [**Non-Interactive Multi-Tenant Scripts**](../../scripts/multitenant/) (`list_only.py`, `list_act_on_live.py`, `async_alarms_workflow.py`)
