# Sophos Fusion HTTP API SDK - Documentation Hub

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Welcome to the documentation suite for **`fusion-api`**, the declarative, zero-boilerplate Python SDK for Sophos Fusion REST and GraphQL APIs.

---

## 🧭 Core Documentation

| Guide | Purpose |
|---|---|
| **[Getting Started](./getting_started.md)** | Installation, authentication, and links to sync, async, multi-tenant, and GraphQL onboarding |
| **[API Reference](./api_reference.md)** | Complete reference for `FusionClient`, `AsyncFusionClient`, transfer/polling helpers, and exceptions |
| **[Architecture](./architecture.md)** | Declarative HTTP architecture, `ContextVar` tenant isolation, and `httpx-retries` |
| **[Schema Compatibility](./schema_compatibility.md)** | Schema compatibility notes, endpoint path differences, and safe schema refresh workflow |

---

## 🗂️ Documentation Navigation

### 1. Getting Started
- **[Getting Started Hub](getting_started/README.md)**: Master onboarding path.
- **[Authentication & Profiles](getting_started/authentication.md)**: OAuth2, `config.ini`, tenant/partner/organization profiles.
- **[Synchronous Client Quickstart](getting_started/sync.md)**: Core HTTP methods (`get`, `post`, `patch`, `put`, `delete`).
- **[Asynchronous Client Quickstart](getting_started/async.md)**: High-concurrency async client with `asyncio`.
- **[Multi-Tenant Partner & Org Operations](getting_started/multitenant.md)**: MSP tenant traversal & context switching.
- **[GraphQL Data Lake](getting_started/graphql.md)**: Events, detections, cases & timelines.
- **[Utilities & Helpers](getting_started/utils.md)**: Formatting, pretty printing, CSV helpers.

### 2. Domain API Guides
- **[Endpoint API Guide](guides/endpoint_api_guide.md)**: Endpoints, isolation, tamper protection, settings, policies, groups.
- **[Firewall Management API Guide](guides/firewall_management_api_guide.md)**: Firewalls, groups, backups, firmware versions.
- **[Common Services API Guide](guides/common_api_guide.md)**: Security alerts, directory users, user groups, admin roles.
- **[Detections API Guide](guides/detections_api_guide.md)**: Threat detections and investigative telemetry *(Legacy REST — see GraphQL guide below)*.
- **[DNS Protection API Guide](guides/dns_protection_api_guide.md)**: Network locations, policies, internal domains.
- **[Account Health Check API Guide](guides/account_health_check_api_guide.md)**: Posture assessment and check snooze.
- **[Audit Logging API Guide](guides/audit_api_guide.md)**: Admin audit events and activity records.
- **[Cases API Guide](guides/cases_api_guide.md)**: Incident cases and investigation management *(Legacy REST — see GraphQL guide below)*.
- **[Live Discover API Guide](guides/live_discover_api_guide.md)**: On-demand live endpoint queries using osquery *(Legacy REST — see GraphQL guide below)*.
- **[SIEM Integration API Guide](guides/siem_integration_api_guide.md)**: Ingestion feeds for security events and alerts.
- **[Tenancy API Guide](guides/tenancy_api_guide.md)**: Partner and Organization customer management.
- **[Web Filtering API Guide](guides/web_filtering_api_guide.md)**: Profiles and custom site lists.
- **[XDR Data Lake Query Guide](guides/xdr_query_api_guide.md)**: SQL queries across the Sophos XDR Data Lake *(Legacy REST — see GraphQL guide below)*.
- **[Transfers & Transaction Polling Guide](guides/transfers_and_polling_guide.md)**: `poll_transaction`, `async_poll_transaction`, `upload_file`, and `download_file`.
- **[Error Handling Guide](guides/error_handling.md)**: Typed exceptions, RateLimitError retry_after, and resilience.
- **[Troubleshooting Guide](guides/troubleshooting.md)**: Solutions for common issues.

### 3. GraphQL Guides
- **[GraphQL Suite Overview](graphql/README.md)**
- **[Events GraphQL Guide](graphql/events_graphql_guide.md)**
- **[Detections GraphQL Guide](graphql/detections_graphql_guide.md)**
- **[Cases GraphQL Guide](graphql/cases_graphql_guide.md)**
- **[Live Endpoint Search GraphQL Guide](graphql/live_endpoint_search_graphql_guide.md)**
- **[Threat Timeline GraphQL Guide](graphql/threat_timeline_graphql_guide.md)**
- **[Identity (ITDR) GraphQL Guide](graphql/identity_graphql_guide.md)**

### 4. Reference & Architecture
- **[API Reference](api_reference.md)**: Complete technical reference for `FusionClient`, `AsyncFusionClient`, transfer/polling helpers, and exceptions.
- **[Multi-Tenant API Reference](guides/multitenant_api_reference.md)**: Complete technical reference for `fusion_api.multitenant` types, orchestration functions, helpers, and result shapes.
- **[Architecture & Design Details](architecture.md)**: Declarative HTTP architecture with Mermaid diagrams, `ContextVar` tenant isolation, and `httpx-retries`.
- **[Multi-Tenant Architecture](guides/multitenant_architecture.md)**: Architectural overview of `fusion_api.multitenant`, dual-semaphore throttling, and async execution flow.
- **[REST API Endpoints Reference](endpoints_reference.md)**: Complete catalog of REST domain `StrEnum` classes, endpoint paths, and query parameters.
- **[GraphQL API Reference](graphql_reference.md)**: Complete catalog of GraphQL Queries and Mutations (`GraphQL.TAEGIS`).
- **[Schema Compatibility & Updates](schema_compatibility.md)**: 21 OpenAPI and 12 GraphQL schema files, provenance limits, drift checks, and update process.

---

## 🔗 Related Resources

- **[Package README](../README.md)**: Overview, feature table, and quick start
- **[GitHub Profile](https://github.com/Mitko-n)**: More SDK repositories by Dimitar Nikolov
