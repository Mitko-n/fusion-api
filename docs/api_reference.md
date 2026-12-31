# Fusion API - API Reference <a id="top"></a>

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Complete technical reference for `FusionClient`, `AsyncFusionClient`, transfer and polling helpers, and the exception hierarchy exported by `fusion_api`.

---

## 🛠️ Clients (`FusionClient` & `AsyncFusionClient`)

Both `FusionClient` (synchronous) and `AsyncFusionClient` (asynchronous) share identical initialization parameters and method names. `AsyncFusionClient` uses `async def` for I/O methods (`authenticate`, `request`, `get`, `post`, `patch`, `put`, `delete`, `graphql`, `close`). Both clients support context-managed tenant switching (`with client.select_tenant(...)` on `FusionClient` and `async with client.select_tenant(...)` with task-isolated `ContextVar` state on `AsyncFusionClient`).

### Constructor

```python
FusionClient(
    client_id: str | None = None,
    client_secret: str | None = None,
    *,
    config_path: str | PathLike[str] | None = None,
    profile: str = "tenant",
    timeout: float | None = None,
    max_retries: int | None = None,
    verify_ssl: bool | str | ssl.SSLContext | None = None,
    transport: httpx.BaseTransport | None = None,  # async client: httpx.AsyncBaseTransport
    event_hooks: Mapping[str, Sequence[Callable[..., Any]]] | None = None,
)
```

- Provide either `client_id` + `client_secret` or `config_path` + `profile`.
- Optional INI profile keys `timeout`, `max_retries`, and `verify_ssl` (`true`/`false`/CA bundle path) are supported; explicit kwargs override INI values, which override defaults (`DEFAULT_TIMEOUT = 30.0`, `DEFAULT_MAX_RETRIES = 5`, `DEFAULT_VERIFY_SSL = True`). CA bundle paths are converted to an `ssl.SSLContext`.
- `transport` is an optional low-level httpx transport wrapped by the configured retry transport. Safe methods (`GET`, `HEAD`, `OPTIONS`, `TRACE`) retry `429`, `502`, `503`, and `504` responses and transient transport failures. Mutating methods are not automatically retried. The policy uses exponential backoff (`backoff_factor=0.5`) with full jitter (`backoff_jitter=1.0`), capped at 120 seconds, and honors valid `Retry-After` headers. `max_retries=0` disables retries. Supply a sync transport to `FusionClient` and an async transport to `AsyncFusionClient`; custom TLS/proxy configuration belongs to that transport.
- `event_hooks` optionally accepts HTTPX `request` and `response` hooks for observability or request customization (use `async def` hooks for `AsyncFusionClient`). Hooks may see authorization headers and response data; track timing via `request.extensions["start_time"]` and log only `url.path` / status codes. See [notebook](../examples/notebooks/event_hooks_audit.ipynb), [sync script](../examples/scripts/sync/event_hooks_audit.py), and [async script](../examples/scripts/async/event_hooks_audit_async.py).
- Concurrent synchronous token refreshes are serialized with a lock; async refreshes use an `asyncio.Lock`. Both clients automatically perform a one-shot OAuth2 token refresh and retry on HTTP `401`.
- Auto-pagination enforces `DEFAULT_MAX_PAGINATION_PAGES = 1000` to guard against runaway cursors.
- Supports context manager usage (`with FusionClient(...) as client:` / `async with AsyncFusionClient(...) as client:`).

### Optional live contract test

The read-only live check is marked `live` and is skipped unless explicitly enabled. Provide the normal INI profile through environment variables; partner/organization profiles also require a tenant ID and API host:

```powershell
$env:FUSION_RUN_LIVE_TESTS = "1"
$env:FUSION_CONFIG_PATH = ".credentials/config.ini"
$env:FUSION_PROFILE = "tenant"
python -m pytest -m live
```

For a partner/organization profile, also set `FUSION_LIVE_TENANT_ID` and `FUSION_LIVE_API_HOST`. The test only performs a one-item GET of the endpoint collection.

### Lifecycle & Tenant Context Methods

| Method | Signature | Description |
|---|---|---|
| `authenticate` | `() -> None` (async on `AsyncFusionClient`) | Authenticate via OAuth2 and resolve `whoami` context (`id`, `idType`, `apiHosts`). |
| `get_client_type` | `() -> str` | Return the current client scope type (`"tenant"`, `"partner"`, `"organization"`, or `"unknown"`). |
| `get_tenant_id` | `() -> str \| None` | Return the active tenant ID (task-local via `ContextVar` on `AsyncFusionClient`). |
| `select_tenant` | `(tenant_id: str, api_host: str) -> _SyncTenantContext` (or `_AsyncTenantContext` on `AsyncFusionClient`) | Switch active context to a target tenant; normalizes hostnames to HTTPS and rejects non-HTTPS or malformed hosts. Usable imperatively or via `with client.select_tenant(...)` (sync) / `async with client.select_tenant(...)` (async). |
| `select_owner` | `() -> None` | Switch active context back to the owner partner or organization context. |
| `close` | `() -> None` (async on `AsyncFusionClient`) | Close the underlying `httpx` HTTP session. |

### HTTP & CRUD Methods

| Method | Signature | Description |
|---|---|---|
| `get` | `(endpoint: str, id: str \| Mapping[str, str] \| Sequence[str] \| None = None, *, params: Mapping[str, Any] \| None = None, auto_paginate: bool = True) -> Any` | Fetch a single item or paginated collection (automatically aggregating numbered or cursor pages when `auto_paginate=True`). |
| `post` | `(endpoint: str, data: Mapping[str, Any] \| None = None, *, id: str \| Mapping[str, str] \| Sequence[str] \| None = None, params: Mapping[str, Any] \| None = None, auto_paginate: bool = False) -> Any` | Create a resource, invoke an action, or run a GraphQL/search request (optionally auto-paginating search responses). |
| `patch` | `(endpoint: str, id: str \| Mapping[str, str] \| Sequence[str] \| None = None, data: Mapping[str, Any] \| None = None, *, params: Mapping[str, Any] \| None = None) -> Any` | Partially update a resource via HTTP `PATCH`. |
| `put` | `(endpoint: str, id: str \| Mapping[str, str] \| Sequence[str] \| None = None, data: Mapping[str, Any] \| None = None, *, params: Mapping[str, Any] \| None = None) -> Any` | Replace a resource via HTTP `PUT`. |
| `delete` | `(endpoint: str, id: str \| Mapping[str, str] \| Sequence[str] \| None = None, *, params: Mapping[str, Any] \| None = None) -> Any` | Delete a resource via HTTP `DELETE`. |
| `graphql` | `(endpoint: str, query: str, *, variables: Mapping[str, Any] \| None = None, operation_name: str \| None = None, raise_on_errors: bool = True) -> dict[str, Any]` | Execute a GraphQL operation and raise `GraphQLError` on HTTP `200` responses containing a non-empty `errors` list. |
| `request` | `(method: str, endpoint: str, *, id: str \| Mapping[str, str] \| Sequence[str] \| None = None, params: Mapping[str, Any] \| None = None, json: Any = None, headers: Mapping[str, str] \| None = None) -> Any` | Send a raw HTTP request with automatic `whoami` auth, path resolution, one-shot `401` token refresh, and error mapping. |

---

## 📦 Transfer & Polling Helpers (`transfers`)

See [Transfers & Transaction Polling Guide](guides/transfers_and_polling_guide.md) for detailed usage examples.

### Constants

| Constant | Description |
|---|---|
| `DEFAULT_CHUNK_SIZE` | Default stream chunk size in bytes for pre-signed file transfers (`1048576` / 1 MiB). |
| `DEFAULT_TIMEOUT` | Default request timeout in seconds for file transfers and polling (`300.0`). |
| `S3_TAR_UPLOAD_HEADERS` | Standard headers for pre-signed S3 `.tar` uploads (`x-amz-server-side-encryption: AES256`, `If-None-Match: *`, `Content-Type: application/x-tar`). |

### File Transfer Helpers

| Function | Signature | Description |
|---|---|---|
| `download_file` / `async_download_file` | `(url: str, output_path: str \| Path, *, chunk_size: int = 1048576, timeout: float = 300.0, verify_ssl: bool \| str \| ssl.SSLContext = True, transport: ... \| None = None) -> DownloadResult` | Atomically stream-download a pre-signed URL to `output_path` via a `.part` temp file and return `download_path`, `file_size`, and `status`. |
| `upload_file` / `async_upload_file` | `(url: str, file_path: str \| Path, *, method: str = "PUT", headers: Mapping[str, str] \| None = None, chunk_size: int = 1048576, timeout: float = 300.0, verify_ssl: bool \| str \| ssl.SSLContext = True, transport: ... \| None = None) -> UploadResult` | Stream-upload a file to a pre-signed URL with `Content-Length` and return `http_status_code`, `file_size`, `checksum_md5`, `file_name`, and `upload_status`. |

### Polling Helpers

| Function | Signature | Description |
|---|---|---|
| `poll_until` / `async_poll_until` | `(fetch_fn, *, is_done=None, done_statuses=("finished", "succeeded", "completed"), failed_statuses=("failed", "cancelled", "error", "timedout"), timeout=300.0, max_attempts=None, base=1.2, cap=30.0, jitter=True, interval=None, retry_api_errors=True, raise_on_timeout=True)` | Poll an arbitrary callable with exponential backoff + jitter until completion, failure status, or timeout. |
| `poll_transaction` / `async_poll_transaction` | `(client, endpoint: str \| StrEnum, *, id=None, params=None, **poll_kwargs) -> dict[str, Any]` | Convenience wrapper around `poll_until` / `async_poll_until` that polls `client.get(endpoint, id=id, params=params)`. |

---

## 🚨 Exception Hierarchy (`exceptions`)

All SDK errors derive from `FusionApiError` (exposing `message`, `status_code`, `error`, `code`, `response_body`, and `request_url`):

```text
FusionApiError
├── BadRequestError            (HTTP 400)
├── AuthenticationError        (HTTP 401)
├── AuthorizationError         (HTTP 403)
├── NotFoundError              (HTTP 404)
├── ConflictError              (HTTP 409)
├── UnprocessableEntityError   (HTTP 422)
├── RateLimitError             (HTTP 429; exposes retry_after from numeric or HTTP-date Retry-After)
├── GraphQLError               (HTTP 200 GraphQL response with non-empty errors; exposes errors, data)
├── TenantNotSelectedError     (Partner/org call without select_tenant)
├── FusionConnectionError      (Transport / connection failure)
├── FusionTimeoutError         (Connect / read / write timeout)
└── InternalServerError        (HTTP 5xx)
    ├── BadGatewayError        (HTTP 502)
    ├── ServiceUnavailableError (HTTP 503)
    └── GatewayTimeoutError    (HTTP 504)
```

For full endpoint catalogs, see [Endpoints Reference](endpoints_reference.md) and [GraphQL Reference](graphql_reference.md). For `fusion_api.multitenant` exports (`process_all_tenants`, `load_tenants`, `print_results`, etc.), see [Multi-Tenant Orchestration API Reference](guides/multitenant_api_reference.md).
