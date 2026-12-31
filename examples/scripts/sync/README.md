# Synchronous Examples Catalog (`examples/scripts/sync`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

This directory contains standalone, runnable examples demonstrating the synchronous `FusionClient` with domain-specific `StrEnum` endpoints.

---

## Example Scripts Overview

| Script | Purpose & Key Concepts | Dominant Endpoints |
| :--- | :--- | :--- |
| **`basic_usage.py`** | Client initialization, reading collections with transparent auto-pagination, inspecting single endpoints and alerts. | `Endpoint.ENDPOINTS`, `Common.ALERTS`, `Endpoint.POLICIES` |
| **`advanced_scenarios.py`** | Resilient retry decorator against `RateLimitError` (`retry_after`) and 5xx errors; parallel querying using `ThreadPoolExecutor`. | `Endpoint.ENDPOINTS`, `Firewall.FIREWALLS`, `Common.ALERTS` |
| **`bulk_tag_endpoints_from_csv.py`** | Reading CSV input, mapping hostnames to endpoint IDs, preparing bulk tag update payloads. | `Endpoint.ENDPOINTS` |
| **`dns_protection_example.py`** | Managing DNS locations, security policies, and internal domain configurations. | `DnsProtection.LOCATIONS`, `DnsProtection.POLICIES` |
| **`exception_handling_example.py`** | Catching typed errors (`AuthenticationError`, `NotFoundError`, `RateLimitError`, `BadRequestError`). | All endpoints & error classes |
| **`event_hooks_audit.py`** | Safe request/response audit logging and latency timing via public `event_hooks=`. | `Endpoint.ENDPOINTS` |
| **`firewall_operations.py`** | Inventorying firewalls, checking firewall groups, reading firmware versions. | `Firewall.FIREWALLS`, `Firewall.GROUPS`, `Firewall.FIRMWARE_VERSIONS` |
| **`live_discover_queries.py`** | Listing predefined queries, initiating runs, polling status, and fetching query results. | `LiveDiscover.QUERIES`, `LiveDiscover.RUNS`, `LiveDiscover.RUN_RESULTS` |
| **`multi_tenant.py`** | Partner and Organization multi-tenant management: listing tenants, switching context via `select_tenant()`, reading tenant inventory, reverting with `select_owner()`. | `Tenancy.PARTNER_TENANTS`, `Endpoint.ENDPOINTS` |
| **`xdr_queries.py`** | Running XDR Data Lake telemetry queries and fetching result sets. | `XdrQuery.RUNS`, `XdrQuery.RUN_RESULTS` |
| **`test_installation.py`** | Quick diagnostic script verifying environment imports, credentials, and enum paths. | Environment & health check |

---

## How to Run

Execute any script directly with Python:

```bash
python examples/scripts/sync/basic_usage.py
python examples/scripts/sync/advanced_scenarios.py
python examples/scripts/sync/firewall_operations.py
```
