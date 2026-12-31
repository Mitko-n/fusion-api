# Multi-Tenant Orchestration - Architecture Overview

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Architectural overview of `fusion_api.multitenant`, showing how tenant rosters, `AsyncFusionClient` context isolation, dual-semaphore throttling, and fault-isolated reporting fit together.

---

## 🔄 Orchestration Flow

```mermaid
flowchart TD
    CSV["tenants.csv"] --> Load["load_tenants()"]
    Load --> Orchestrator["process_all_tenants()"]
    Orchestrator --> TSem["tenant_semaphore (max_concurrent_tenants)"]
    TSem --> Tenant["process_tenant()"]
    Tenant --> Ctx["client.select_tenant(id, apiHost)"]
    Ctx --> List["list_resources(client, **list_kwargs)"]
    List --> Check{"act_on_resource provided?"}
    Check -- No --> Result["build_tenant_result()"]
    Check -- Yes --> ASem["action_semaphore (max_concurrent_act_on)"]
    ASem --> Act["apply_action_to_resource()"]
    Act --> Result
    Result --> Print["print_results()"]
```

---

## ⚡ Async Execution Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Caller
    participant Orchestrator as process_all_tenants()
    participant TTask as process_tenant()
    participant Client as AsyncFusionClient
    participant ATask as apply_action_to_resource()

    Caller->>Orchestrator: await process_all_tenants(client, tenants, ...)
    Note over Orchestrator: Create tenant_semaphore & global action_semaphore
    par TaskGroup across tenants
        Orchestrator->>TTask: spawn process_tenant(tenant)
        TTask->>TTask: acquire tenant_semaphore
        TTask->>Client: async with client.select_tenant(id, apiHost)
        Note over Client: ContextVar isolates tenant headers/host per task
        TTask->>Client: await list_resources(client, **list_kwargs)
        Client-->>TTask: resources
        opt act_on_resource provided
            par TaskGroup across resources
                TTask->>ATask: spawn apply_action_to_resource(resource)
                ATask->>ATask: acquire global action_semaphore
                ATask->>Client: await act_on_resource(client, resource, **act_on_kwargs)
                Client-->>ATask: action response / error
                ATask-->>TTask: normalized action result
            end
        end
        TTask-->>Orchestrator: build_tenant_result(...)
    end
    Orchestrator-->>Caller: list[JSONDict]
```

---

## 🧱 Design Principles

1. **Adapter Separation**: Domain logic (`list_resources` and `act_on_resource`) is decoupled from concurrency, tenant switching, and result aggregation.
2. **Task-Isolated Multi-Tenancy**: `AsyncFusionClient.select_tenant()` uses `contextvars.ContextVar`, so concurrent `process_tenant()` tasks share one HTTP connection pool without leaking tenant headers or hosts across tasks.
3. **Global Rate Protection**: `action_semaphore` is shared across all tenants so total concurrent write/action requests never exceed `max_concurrent_act_on`.
4. **Error Isolation**: Per-tenant and per-resource exceptions are captured into structured result dictionaries rather than aborting sibling tasks.
