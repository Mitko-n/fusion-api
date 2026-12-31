# Error Handling Guide

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Learn how `fusion-api` maps Sophos HTTP status codes to typed Python exceptions and how to design resilient error handling.

---

## 1. Exception Hierarchy

All SDK exceptions inherit from `FusionApiError`:

```text
FusionApiError (base)
├── AuthenticationError (401)
├── AuthorizationError (403)
├── NotFoundError (404)
├── BadRequestError (400)
├── ConflictError (409)
├── UnprocessableEntityError (422)
├── RateLimitError (429) -> includes retry_after property
├── InternalServerError (500)
├── BadGatewayError (502)
├── ServiceUnavailableError (503)
├── GatewayTimeoutError (504)
├── FusionConnectionError
└── FusionTimeoutError
```

---

## 2. Granular Catching Patterns

```python
from fusion_api import (
    FusionClient,
    Endpoint,
    RateLimitError,
    NotFoundError,
    AuthenticationError,
    FusionApiError,
)

try:
    with FusionClient(config_path=".credentials/config.ini", profile="tenant") as client:
        ep = client.get(Endpoint.ENDPOINTS, id="invalid-id")
except NotFoundError as exc:
    print(f"Resource does not exist: {exc.message} (HTTP {exc.status_code})")
except RateLimitError as exc:
    print(f"Throttled! Back off for {exc.retry_after} seconds.")
except AuthenticationError as exc:
    print("Invalid client_id or client_secret.")
except FusionApiError as exc:
    print(f"General API error: {exc.message} (Code: {exc.code})")
```

---

## 3. Resilient Retries on 429 & 5xx

See `examples/scripts/sync/advanced_scenarios.py` and `examples/scripts/async/advanced_scenarios_async.py` for reusable decorators implementing exponential backoff with `RateLimitError.retry_after`.
