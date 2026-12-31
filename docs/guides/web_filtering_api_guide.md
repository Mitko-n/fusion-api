# Web Filtering API Guide (`WebFiltering`)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Manage Web Filtering security profiles, custom site lists, and categorization using `fusion-api`.

---

## 1. Endpoints & Operations

| Capability | Enum Constant | Path Template | Supported Methods |
| :--- | :--- | :--- | :--- |
| **Web Filter Profiles** | `WebFiltering.PROFILES` | `/web-filters/v1/profiles` | `get()`, `post()` |
| **Profile Detail** | `WebFiltering.PROFILE_DETAIL` | `/web-filters/v1/profiles/{id}` | `get(id=...)`, `patch()`, `delete()` |
| **Custom Site Lists** | `WebFiltering.SITE_LISTS` | `/web-filters/v1/site-lists` | `get()`, `post()` |
| **Site List Detail** | `WebFiltering.SITE_LIST_DETAIL` | `/web-filters/v1/site-lists/{id}` | `get(id=...)`, `patch()`, `delete()` |

---

## 2. Usage Examples

```python
from fusion_api import FusionClient, WebFiltering

with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
    # 1. Read existing web filtering profiles
    profiles = client.get(WebFiltering.PROFILES)
    for p in profiles.get("items", []):
        print(f"Profile: {p.get('name')} (ID: {p['id']})")

    # 2. Read custom site lists
    site_lists = client.get(WebFiltering.SITE_LISTS)
    print(f"Total custom site lists: {len(site_lists.get('items', []))}")
```
