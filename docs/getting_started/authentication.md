# Authentication & Credential Setup

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A guide to authenticating with Sophos Fusion APIs using `fusion-api`.

The SDK utilizes OAuth 2.0 Client Credentials and automatic token renewal.

---

## Authentication Flow

```mermaid
sequenceDiagram
    participant App as Python Application
    participant SDK as fusion-api (FusionClient)
    participant OAuth as Sophos OAuth2 (/oauth2/token)
    participant WhoAmI as Sophos Fusion (/whoami/v1)
    participant API as Sophos Regional Data API

    App->>SDK: FusionClient(config_path=...)
    SDK->>OAuth: POST client_id & client_secret
    OAuth-->>SDK: access_token, expires_in
    SDK->>WhoAmI: GET /whoami/v1 (Bearer token)
    WhoAmI-->>SDK: idType, id, dataRegion apiHosts
    SDK-->>App: Client Ready (Authenticated & Scoped)
    App->>SDK: client.get(Endpoint.ENDPOINTS)
    SDK->>API: GET /endpoint/v1/endpoints (Bearer + X-Tenant-ID)
    API-->>SDK: JSON Response
    SDK-->>App: Dict / Collection
```

1. **OAuth2 Handshake**: Exchanges `client_id` and `client_secret` for a Bearer token.
2. **Context Discovery (`whoami`)**: Resolves account scope (`tenant`, `partner`, or `organization`) and region-specific base URLs (e.g., `https://api-us01.central.sophos.com`).
3. **Transparent Token Refresh**: Access tokens are verified prior to each request and renewed proactively before expiry.

---

## Configuration File (`config.ini`)

Place credentials in `.credentials/config.ini`:

```ini
[tenant]
client_id = your_tenant_client_id
client_secret = your_tenant_client_secret

[partner]
client_id = your_partner_client_id
client_secret = your_partner_client_secret

[organization]
client_id = your_org_client_id
client_secret = your_org_client_secret
```

---

## Client Initialization Modes

### 1. INI File Configuration (Recommended)

```python
from fusion_api import FusionClient

# Synchronous
with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    print(f"Logged in as: {client.get_client_type()}")
```

```python
import asyncio
from fusion_api import AsyncFusionClient


# Asynchronous
async def main():
    async with AsyncFusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        print(f"Logged in as: {client.get_client_type()}")


asyncio.run(main())
```

### 2. Direct Credentials

```python
from fusion_api import FusionClient

client = FusionClient(
    client_id="your_client_id",
    client_secret="your_client_secret",
)
```

### 3. Mixed / Override Mode

Pass explicit credentials that override profile values in the INI file:

```python
client = FusionClient(
    client_secret="temporary_override_secret",
    config_path=".credentials/config.ini",
    profile="tenant",
)
```

---

## Scope & Context Inspection

```python
client_type = client.get_client_type()  # 'tenant', 'partner', or 'organization'
active_tenant_id = client.get_tenant_id()
```
