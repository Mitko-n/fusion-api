# Troubleshooting Guide

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Common issues encountered when working with Sophos Fusion APIs and how to resolve them.

---

## 1. `ModuleNotFoundError: No module named 'fusion_api'`

- **Cause**: Running a standalone script without installing the package or without adding repo root to `sys.path`.
- **Solution**:
  ```bash
  pip install -e .
  ```
  Or run scripts using `python examples/scripts/sync/basic_usage.py` (which includes automatic root discovery).

---

## 2. `Profile 'tenant' not found in config.ini`

- **Cause**: The configuration file was not found or lacks the requested `[tenant]` or `[partner]` section.
- **Solution**:
  1. Ensure `.credentials/config.ini` exists.
  2. Copy `.credentials/config.ini.example` to `.credentials/config.ini` and insert valid credentials.
  3. Ensure the section name matches the `profile` parameter:
     ```ini
     [tenant]
     client_id = ...
     client_secret = ...
     ```

---

## 3. `TooManyRequests (Status: 429)`

- **Cause**: Sophos Fusion API enforces regional rate limits (typically 50-100 requests per minute).
- **Solution**:
  - Catch `RateLimitError` and inspect `exc.retry_after` (seconds).
  - Use `asyncio.Semaphore(3)` in async scripts to bound concurrent requests.
  - Apply `with_resilient_retries` from `examples/scripts/sync/advanced_scenarios.py`.

---

## 4. `Required HTTP query parameter ids missing in request (Status: 400)`

- **Cause**: Some endpoints (e.g. `GET /detections/v1/detections`) require specific mandatory query parameters like `ids`.
- **Solution**:
  Pass required parameters via `params={"ids": "det1,det2"}`:
  ```python
  client.get(Detections.DETECTIONS, params={"ids": "id1,id2"})
  ```
