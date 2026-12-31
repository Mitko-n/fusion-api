# Getting Started Hub (`fusion-api`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Welcome to the onboarding guides for the **Sophos Fusion HTTP API SDK**.

Choose a guide below to get up and running:

---

## 📚 Guides by Topic

| Guide | Description | Key Modules |
| :--- | :--- | :--- |
| **[Authentication Setup](./authentication.md)** | Credential setup, OAuth2 client credentials, `config.ini`, and profile discovery | `FusionClient`, `config.ini` |
| **[Synchronous SDK](./sync.md)** | Blocking execution, CRUD engine, and transparent pagination | `FusionClient`, `Endpoint`, `Common` |
| **[Asynchronous SDK](./async.md)** | High-concurrency async/await client with `asyncio` | `AsyncFusionClient`, `asyncio.TaskGroup` |
| **[Multi-Tenant Management](./multitenant.md)** | Partner/MSP tenant traversal and dynamic context switching | `Tenancy.PARTNER_TENANTS`, `select_tenant()` |
| **[GraphQL Data Lake](./graphql.md)** | Advanced querying across security events, detections, and timelines | `GraphQL.TAEGIS` |
| **[Utilities & Helpers](./utils.md)** | Data formatting, pretty-printing, and path resolution | `examples.common` |

---

## 🚀 Recommended Learning Path

```mermaid
flowchart LR
    Auth["1. Authentication<br/>(config.ini setup)"] --> Choice{"2. Choose Runtime"}
    Choice -->|Procedural / Scripts| Sync["3a. Sync Client<br/>(FusionClient)"]
    Choice -->|High Concurrency| Async["3b. Async Client<br/>(AsyncFusionClient)"]
    Sync --> Advanced{"4. Advanced Workflows"}
    Async --> Advanced
    Advanced --> Multi["Multi-Tenant Switching<br/>(select_tenant)"]
    Advanced --> GQL["GraphQL Data Lake<br/>(Security Events & Detections)"]
```
