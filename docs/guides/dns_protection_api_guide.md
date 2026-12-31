# DNS Protection API Guide (`DnsProtection`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Manage DNS Protection network locations, security policies, and internal domain configurations.

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Locations Catalog** | `DnsProtection.LOCATIONS` | `/dns-protection/v2/locations` | `get()`, `post()` |
| **Location Detail** | `DnsProtection.LOCATION_DETAIL` | `/dns-protection/v2/locations/{id}` | `get()`, `patch()`, `delete()` |
| **Security Policies** | `DnsProtection.POLICIES` | `/dns-protection/v2/policies` | `get()`, `post()` |
| **Policy Detail** | `DnsProtection.POLICY_DETAIL` | `/dns-protection/v2/policies/{id}` | `get()`, `patch()`, `delete()` |
| **Internal Domains** | `DnsProtection.INTERNAL_DOMAINS` | `/dns-protection/v2/internal-domains` | `get()`, `patch()` |

---

## 2. Usage Examples

```python
from fusion_api import FusionClient, DnsProtection

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # 1. Read DNS locations
    locations = client.get(DnsProtection.LOCATIONS)
    print(f"Total locations: {len(locations.get('items', []))}")

    # 2. Read DNS security policies
    policies = client.get(DnsProtection.POLICIES)
    print(f"Total policies: {len(policies.get('items', []))}")

    # 3. Read internal domains
    domains = client.get(DnsProtection.INTERNAL_DOMAINS)
    print(f"Internal domains: {domains}")
```
