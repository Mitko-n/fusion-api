# Example Scripts (`examples/scripts`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Runnable Python scripts demonstrating synchronous, asynchronous, and multi-tenant workflows with **`fusion-api`**.

---

## 📁 Collections

| Path | Description |
|---|---|
| [`quickstart.py`](./quickstart.py) | Top-level dual sync & async quickstart with timing comparison |
| [**`sync/`**](./sync/README.md) | Synchronous `FusionClient` examples (`basic_usage.py`, `advanced_scenarios.py`, `test_installation.py`, and more) |
| [**`async/`**](./async/README.md) | Asynchronous `AsyncFusionClient` examples using `asyncio.TaskGroup()` and `asyncio.Semaphore` |
| [**`multitenant/`**](./multitenant/) | Concurrent cross-tenant batch workflows built on `fusion_api.multitenant` (`list_only.py`, `list_act_on_live.py`, `async_alarms_workflow.py`) |

---

## ⚡ Quick Run

```bash
python examples/scripts/sync/test_installation.py
python examples/scripts/quickstart.py
```
