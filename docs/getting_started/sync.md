# Getting Started with Synchronous SDK (`FusionClient`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

This guide walks you through setting up and running your first synchronous calls with `fusion-api`.

---

## 1. Quick Example

```python
from fusion_api import FusionClient, Endpoint, Common

# Initialize client using config.ini
with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # 1. Read entire collection (automatic multi-page aggregation)
    endpoints = client.get(Endpoint.ENDPOINTS)
    print(f"Total endpoints found: {len(endpoints['items'])}")

    # 2. Read single endpoint by ID
    ep_id = endpoints["items"][0]["id"]
    detail = client.get(Endpoint.ENDPOINTS, id=ep_id)
    print(f"Hostname: {detail['hostname']}, Health: {detail['health']['overall']}")

    # 3. Read active alerts with query parameters
    alerts = client.get(Common.ALERTS, params={"pageSize": 20, "severity": "high"})
    print(f"High severity alerts: {len(alerts.get('items', []))}")
```

---

## 2. Core HTTP Operations

Unlike legacy SDKs with separate methods for every endpoint, `FusionClient` uses 5 declarative HTTP methods:

### `get(endpoint, id=None, params=None, auto_paginate=True)`
- When `id` is omitted: Fetches the collection and automatically traverses numbered (`pages.total`) and keyset cursor (`pages.nextKey`) pagination.
- When `id` is provided: Appends or substitutes the ID and fetches the single resource.

### `post(endpoint, data=None, *, id=None, params=None)`
- Executes an HTTP `POST` to create resources, run scans, or execute actions.

### `patch(endpoint, id=None, data=None, *, params=None)`
- Executes an HTTP `PATCH` to partially update existing resources or settings.

### `put(endpoint, id=None, data=None, *, params=None)`
- Executes an HTTP `PUT` to replace or update existing resources or settings.

### `delete(endpoint, id=None, *, params=None)`
- Executes an HTTP `DELETE` to remove resources.

---

## 3. Working with Endpoints

Endpoints are defined as domain `StrEnum` constants:

```python
from fusion_api import Endpoint, Firewall, Common, DnsProtection

client.get(Endpoint.ENDPOINTS)
client.get(Firewall.FIREWALLS)
client.get(Common.ALERTS)
client.get(DnsProtection.LOCATIONS)
```
