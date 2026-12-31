# Multi-Tenant Orchestration - API Reference

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Complete technical reference for all public types, orchestration functions, helpers, and result structures exported by `fusion_api.multitenant`.

---

## 📌 Type Aliases & Constants

| Symbol | Definition | Description |
|---|---|---|
| `JSONDict` | `dict[str, Any]` | Generic JSON object dictionary |
| `ListResources` | `Callable[..., Awaitable[list[JSONDict]]]` | Async adapter callable for listing tenant resources |
| `ActOnResource` | `Callable[..., Awaitable[JSONDict]]` | Async adapter callable for acting on one resource |
| `REQUIRED_TENANT_FIELDS` | `frozenset({"id", "name", "apiHost"})` | Mandatory columns in tenant CSV files |

---

## 📂 Tenant & Resource Helpers

### `load_tenants(path: str | Path) -> list[dict[str, str]]`
Load and validate tenant records from a UTF-8 CSV file (`utf-8-sig`).
- **Validates**: Required columns (`id`, `name`, `apiHost`), non-empty file, non-empty values per row.
- **Normalizes**: Strips whitespace and normalizes `apiHost` via `normalize_api_host()`.
- **Raises**: `ValueError` on missing columns, empty file, empty fields, or invalid `apiHost`.

### `normalize_api_host(value: str) -> str`
Normalize an API host string and require HTTPS.
- Prepends `https://` if no scheme is present and strips trailing `/`.
- Normalizes the HTTPS scheme regardless of case and rejects malformed hosts, credentials, query strings, and fragments.
- **Raises**: `ValueError` if empty, malformed, or if a non-HTTPS scheme is used.

### `resource_id(resource: Mapping[str, Any]) -> str`
Extract a non-empty `id` or `resourceId` string from a resource dictionary.
- **Raises**: `ValueError` if neither key exists or the value is blank.

### `utc_now() -> str`
Return the current UTC timestamp as an ISO 8601 string with a `Z` suffix.

---

## ⚙️ Orchestration Functions

### `process_all_tenants(...)`
```python
async def process_all_tenants(
    client: AsyncFusionClient,
    tenants: Sequence[Mapping[str, str]],
    *,
    list_resources: ListResources,
    list_kwargs: Mapping[str, Any] | None = None,
    act_on_resource: ActOnResource | None = None,
    act_on_kwargs: Mapping[str, Any] | None = None,
    max_concurrent_tenants: int = 5,
    max_concurrent_act_on: int = 10,
    run_id: str | None = None,
) -> list[JSONDict]
```
Main entry point. Creates tenant and action semaphores, runs `process_tenant()` concurrently via `asyncio.TaskGroup`, and returns one result dictionary per tenant.
- **Raises**: `ValueError` if `max_concurrent_tenants < 1` or `max_concurrent_act_on < 1` (or bool).

### `process_tenant(...)`
Processes a single tenant inside `async with tenant_semaphore:` and `async with client.select_tenant(tenant["id"], tenant["apiHost"]):`, catching non-cancellation exceptions so sibling tenants continue.

### `apply_actions_to_resources(...)`
Runs `apply_action_to_resource()` concurrently across `resources` using `action_semaphore` (returns `[]` when `act_on_resource is None`).

### `apply_action_to_resource(...)`
Validates `resource_id(resource)`, acquires `action_semaphore`, invokes `act_on_resource(client, resource, **act_on_kwargs)`, and normalizes `FusionApiError` or unexpected exceptions into an action result dictionary.

### `build_tenant_result(...)`
Aggregates tenant metadata, `status` (`"succeeded"`, `"partially_succeeded"`, or `"failed"`), `statistics`, `items`, and `act_on_results`.

---

## 📊 Reporting

### `print_results(...)`
```python
def print_results(
    results: Sequence[JSONDict],
    *,
    title: str = "MULTI-TENANT RESOURCE SUMMARY",
    resource_name: str | None = None,
    operation: str | None = None,
) -> None
```
Prints a formatted summary of tenant statuses, listed counts, and executed/failed action counts. When `operation` is `None`, it auto-detects `"list"` vs `"list_act_on"` from `statistics["act_on_count"]`.

---

## 📦 Tenant Result Structure

Each dictionary returned by `process_all_tenants()` has the following shape:

```json
{
  "tenant": {"id": "...", "name": "...", "apiHost": "https://..."},
  "success": true,
  "orchestration_success": true,
  "all_actions_succeeded": true,
  "status": "succeeded",
  "error": null,
  "run_id": "...",
  "started_at": "2026-11-17T10:00:00Z",
  "completed_at": "2026-11-17T10:00:01Z",
  "statistics": {
    "resource_count": 10,
    "act_on_count": 10,
    "executed_act_on_count": 10,
    "act_on_success_count": 10,
    "act_on_failure_count": 0
  },
  "items": [...],
  "act_on_results": [...]
}
```
