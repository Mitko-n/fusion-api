# Getting Started with Asynchronous SDK (`AsyncFusionClient`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A guide to high-throughput, non-blocking calls using `AsyncFusionClient` with Python's native `asyncio`.

---

## 1. Quick Example

```python
import asyncio
from fusion_api import AsyncFusionClient, Endpoint, Firewall, Common


async def main():
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        # Concurrent fetching of collections using structured concurrency (Python 3.12+)
        async with asyncio.TaskGroup() as tg:
            ep_task = tg.create_task(client.get(Endpoint.ENDPOINTS, params={"pageSize": 50}))
            fw_task = tg.create_task(client.get(Firewall.FIREWALLS, params={"pageSize": 50}))
            al_task = tg.create_task(client.get(Common.ALERTS, params={"pageSize": 20}))

        endpoints = ep_task.result()
        firewalls = fw_task.result()
        alerts = al_task.result()

        print(f"Endpoints: {len(endpoints.get('items', []))}")
        print(f"Firewalls: {len(firewalls.get('items', []))}")
        print(f"Alerts:    {len(alerts.get('items', []))}")


asyncio.run(main())
```

---

## 2. Concurrency Control with `asyncio.Semaphore`

When querying hundreds of endpoints or firewalls, throttle concurrency to respect Sophos rate limits:

```python
sem = asyncio.Semaphore(5)  # 5 concurrent requests maximum


async def fetch_endpoint_safely(client, ep_id):
    async with sem:
        return await client.get(Endpoint.ENDPOINTS, id=ep_id)
```

---

## 3. Asynchronous HTTP Methods

- `await client.get(endpoint, id=None, params=None, auto_paginate=True)`
- `await client.post(endpoint, data=None, *, id=None, params=None)`
- `await client.patch(endpoint, id=None, data=None, *, params=None)`
- `await client.put(endpoint, id=None, data=None, *, params=None)`
- `await client.delete(endpoint, id=None, *, params=None)`
