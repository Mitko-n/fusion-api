# Asynchronous Examples Catalog (`examples/scripts/async`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

This directory contains standalone, non-blocking Python examples demonstrating `AsyncFusionClient` with domain `StrEnum` endpoints and `asyncio`.

---

## Asynchronous Example Scripts

| Script | Purpose & Key Concepts | Dominant Endpoints |
| :--- | :--- | :--- |
| **`basic_usage_async.py`** | Async client lifecycle (`async with`), concurrent collection fetching using `asyncio.TaskGroup()`. | `Endpoint.ENDPOINTS`, `Common.ALERTS` |
| **`advanced_scenarios_async.py`** | Non-blocking retry decorator with `asyncio.sleep`, `RateLimitError.retry_after` awareness, concurrency limiting with `asyncio.Semaphore`. | `Endpoint.ENDPOINTS`, `Common.ALERTS` |
| **`bulk_tag_endpoints_from_csv_async.py`** | Concurrent batch processing of CSV tag assignments with bounded concurrency. | `Endpoint.ENDPOINTS` |
| **`dns_protection_example_async.py`** | Non-blocking parallel queries across DNS locations, policies, and internal domains. | `DnsProtection.LOCATIONS`, `DnsProtection.POLICIES` |
| **`exception_handling_example_async.py`** | Exception containment across concurrent tasks with `asyncio.TaskGroup()` and `except*`. | All domain endpoints |
| **`event_hooks_audit_async.py`** | Safe async request/response audit logging and latency timing via public `event_hooks=`. | `Endpoint.ENDPOINTS` |
| **`firewall_operations_async.py`** | Concurrent querying of firewalls, firewall groups, and firmware versions. | `Firewall.FIREWALLS`, `Firewall.GROUPS` |
| **`live_discover_queries_async.py`** | Async query listing, run polling, and result retrieval. | `LiveDiscover.QUERIES`, `LiveDiscover.RUNS` |
| **`multi_tenant_async.py`** | Async partner/organization tenant traversal with dynamic context switching. | `Tenancy.PARTNER_TENANTS`, `Endpoint.ENDPOINTS` |
| **`tenant_context_management_async.py`** | Concurrently generating tenant health and alert summaries. | `Tenancy.PARTNER_TENANTS`, `Common.ALERTS` |
| **`xdr_queries_async.py`** | Non-blocking telemetry querying of the Sophos XDR Data Lake. | `XdrQuery.RUNS`, `XdrQuery.RUN_RESULTS` |

---

## How to Run

Execute any script using Python:

```bash
python examples/scripts/async/basic_usage_async.py
python examples/scripts/async/advanced_scenarios_async.py
python examples/scripts/async/firewall_operations_async.py
```
