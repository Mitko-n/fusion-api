"""Safe asynchronous multi-tenant LIST -> optional ACT_ON orchestration."""

from __future__ import annotations

import asyncio
import csv
import logging
from collections.abc import Awaitable, Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, TypedDict, cast
from uuid import uuid4

from .client import AsyncFusionClient, _normalize_api_host
from .exceptions import FusionApiError

logger = logging.getLogger(__name__)
type JSONDict = dict[str, Any]
type ListResources = Callable[..., Awaitable[list[JSONDict]]]
type ActOnResource = Callable[..., Awaitable[JSONDict]]
REQUIRED_TENANT_FIELDS = frozenset({"id", "name", "apiHost"})


class TenantStatistics(TypedDict):
    """Per-tenant resource and action execution counts."""

    resource_count: int
    act_on_count: int
    executed_act_on_count: int
    act_on_success_count: int
    act_on_failure_count: int


class ActionResult(TypedDict):
    """Normalized per-resource action execution outcome."""

    resource: JSONDict
    resource_id: str | None
    act_on_kwargs: dict[str, Any]
    success: bool
    response: Any
    error: str | None
    request_id: str | None
    status_code: int | None
    executed: bool
    outcome: Literal["succeeded", "failed", "invalid_resource"]
    completed_at: str


class TenantResult(TypedDict):
    """Aggregated orchestration result for a single tenant."""

    tenant: dict[str, str]
    success: bool
    orchestration_success: bool
    all_actions_succeeded: bool
    status: Literal["failed", "partially_succeeded", "succeeded"]
    error: str | None
    run_id: str | None
    started_at: str | None
    completed_at: str
    statistics: TenantStatistics
    items: list[JSONDict]
    act_on_results: list[ActionResult]


def _positive_int(value: int, name: str) -> int:
    """Validate and return a positive integer.

    Args:
        value: The value to validate.
        name: Name of the parameter (used in error messages).

    Returns:
        The validated positive integer.

    Raises:
        ValueError: If value is not a positive integer (excludes booleans).

    """
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return value


def normalize_api_host(value: str) -> str:
    """Normalize an API host and require HTTPS for tenant traffic."""
    return _normalize_api_host(value, name="apiHost")


def load_tenants(path: str | Path) -> list[dict[str, str]]:
    """Load and validate tenant records from a UTF-8 CSV file."""
    resolved_path = Path(path).expanduser().resolve()
    with resolved_path.open(encoding="utf-8-sig", newline="") as file_handle:
        reader = csv.DictReader(file_handle)
        missing_columns = set(REQUIRED_TENANT_FIELDS) - set(reader.fieldnames or [])
        if missing_columns:
            raise ValueError(f"{resolved_path}: missing columns: {sorted(missing_columns)}")
        tenants = [dict(row) for row in reader]

    if not tenants:
        raise ValueError(f"{resolved_path}: no tenants found")

    for row_number, tenant in enumerate(tenants, 2):
        missing_values = {key for key in REQUIRED_TENANT_FIELDS if not (tenant.get(key) or "").strip()}
        if missing_values:
            raise ValueError(f"{resolved_path}: row {row_number} missing values: {sorted(missing_values)}")
        tenant["id"] = tenant["id"].strip()
        tenant["name"] = tenant["name"].strip()
        tenant["apiHost"] = normalize_api_host(tenant["apiHost"])

    return tenants


def utc_now() -> str:
    """Get current UTC time as ISO 8601 string with Z suffix.

    Returns:
        ISO 8601 timestamp string (e.g., "2026-09-22T13:40:37.123Z").

    """
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def resource_id(resource: Mapping[str, Any]) -> str:
    """Return a valid resource ID or reject the resource before an API call."""
    value = resource.get("id") or resource.get("resourceId")
    if value is None or not str(value).strip():
        raise ValueError("Resource does not contain a valid id or resourceId")
    return str(value).strip()


def build_tenant_result(
    tenant: Mapping[str, str],
    orchestration_success: bool,
    *,
    error: str | None = None,
    resources: Sequence[JSONDict] | None = None,
    act_on_results: Sequence[ActionResult] | Sequence[Mapping[str, Any]] | None = None,
    started_at: str | None = None,
    completed_at: str | None = None,
    run_id: str | None = None,
) -> TenantResult:
    """Build a comprehensive result dictionary for tenant processing.

    Aggregates tenant information, resources, actions, and statistics into a
    structured result dictionary used for reporting and tracking.

    Args:
        tenant: Tenant configuration mapping (id, name, apiHost).
        orchestration_success: Whether tenant processing succeeded without exceptions.
        error: Error message if orchestration failed (None if successful).
        resources: List of resources fetched from the API.
        act_on_results: List of action results applied to resources.
        started_at: ISO 8601 timestamp when processing started.
        completed_at: ISO 8601 timestamp when processing completed (auto-set to now if not provided).
        run_id: Unique run identifier for this orchestration.

    Returns:
        Dictionary containing tenant info, status, statistics, and detailed results:
            - tenant: Tenant configuration
            - success: True if orchestration and all actions succeeded
            - status: One of "failed", "partially_succeeded", or "succeeded"
            - statistics: Counts of resources and actions (executed, succeeded, failed)
            - items: List of resources
            - act_on_results: List of action results

    """
    resource_items = list(resources or [])
    actions = cast(list[ActionResult], list(act_on_results or []))
    failures = sum(not action["success"] for action in actions)
    executed = sum(action.get("executed", False) for action in actions)
    all_actions_succeeded = failures == 0

    status: Literal["failed", "partially_succeeded", "succeeded"] = (
        "failed" if not orchestration_success else "partially_succeeded" if failures else "succeeded"
    )

    return {
        "tenant": dict(tenant),
        "success": orchestration_success and all_actions_succeeded,
        "orchestration_success": orchestration_success,
        "all_actions_succeeded": all_actions_succeeded,
        "status": status,
        "error": error,
        "run_id": run_id,
        "started_at": started_at,
        "completed_at": completed_at or utc_now(),
        "statistics": {
            "resource_count": len(resource_items),
            "act_on_count": len(actions),
            "executed_act_on_count": executed,
            "act_on_success_count": len(actions) - failures,
            "act_on_failure_count": failures,
        },
        "items": resource_items,
        "act_on_results": actions,
    }


async def apply_action_to_resource(
    client: AsyncFusionClient,
    resource: JSONDict,
    action_semaphore: asyncio.Semaphore,
    act_on_resource: ActOnResource,
    act_on_kwargs: Mapping[str, Any],
    *,
    tenant_name: str,
    run_id: str,
) -> ActionResult:
    """Execute one resource action with normalized error reporting."""
    try:
        current_resource_id = resource_id(resource)
    except ValueError as exc:
        logger.warning(
            "run_id=%s tenant=%s resource rejected: %s",
            run_id,
            tenant_name,
            exc,
        )
        return {
            "resource": resource,
            "resource_id": None,
            "act_on_kwargs": dict(act_on_kwargs),
            "success": False,
            "response": None,
            "error": str(exc),
            "request_id": None,
            "status_code": None,
            "executed": False,
            "outcome": "invalid_resource",
            "completed_at": utc_now(),
        }

    action_kwargs = dict(act_on_kwargs)

    async with action_semaphore:
        try:
            logger.info(
                "run_id=%s tenant=%s resource_id=%s action started",
                run_id,
                tenant_name,
                current_resource_id,
            )
            response = await act_on_resource(client, resource, **act_on_kwargs)
            logger.info(
                "run_id=%s tenant=%s resource_id=%s action succeeded",
                run_id,
                tenant_name,
                current_resource_id,
            )
            return {
                "resource": resource,
                "resource_id": current_resource_id,
                "act_on_kwargs": action_kwargs,
                "success": True,
                "response": response,
                "error": None,
                "request_id": None,
                "status_code": None,
                "executed": True,
                "outcome": "succeeded",
                "completed_at": utc_now(),
            }
        except asyncio.CancelledError:
            logger.warning(
                "run_id=%s tenant=%s resource_id=%s action cancelled",
                run_id,
                tenant_name,
                current_resource_id,
            )
            raise
        except FusionApiError as exc:
            logger.exception(
                "run_id=%s tenant=%s resource_id=%s API action failed",
                run_id,
                tenant_name,
                current_resource_id,
            )
            return {
                "resource": resource,
                "resource_id": current_resource_id,
                "act_on_kwargs": action_kwargs,
                "success": False,
                "response": None,
                "error": str(exc),
                "request_id": getattr(exc, "request_id", None),
                "status_code": getattr(exc, "status_code", None),
                "executed": True,
                "outcome": "failed",
                "completed_at": utc_now(),
            }
        except Exception as exc:  # Keep sibling resource tasks running.
            logger.exception(
                "run_id=%s tenant=%s resource_id=%s unexpected action failure",
                run_id,
                tenant_name,
                current_resource_id,
            )
            return {
                "resource": resource,
                "resource_id": current_resource_id,
                "act_on_kwargs": action_kwargs,
                "success": False,
                "response": None,
                "error": str(exc),
                "request_id": None,
                "status_code": None,
                "executed": True,
                "outcome": "failed",
                "completed_at": utc_now(),
            }


async def apply_actions_to_resources(
    client: AsyncFusionClient,
    resources: Sequence[JSONDict],
    act_on_resource: ActOnResource | None,
    act_on_kwargs: Mapping[str, Any] | None,
    action_semaphore: asyncio.Semaphore,
    *,
    tenant_name: str,
    run_id: str,
) -> list[ActionResult]:
    """Apply an action to multiple resources concurrently with global rate limiting.

    Executes act_on_resource for each resource respecting the action semaphore to
    enforce global concurrency limits across all tenants.

    Args:
        client: Authenticated Sophos Fusion API client.
        resources: Sequence of resources to apply actions to.
        act_on_resource: Async function to execute per resource (None = skip actions).
        act_on_kwargs: Keyword arguments to pass to act_on_resource.
        action_semaphore: Semaphore for global action concurrency control.
        tenant_name: Name of the tenant (for logging).
        run_id: Unique run identifier (for logging).

    Returns:
        List of action result dictionaries (one per resource) containing:
            - resource_id: ID of the affected resource
            - success: Whether the action succeeded
            - outcome: Result type ("succeeded", "failed", "invalid_resource")
            - response: API response data (if successful)
            - error: Error message (if failed)
            - executed: Whether the action was actually executed

    """
    if act_on_resource is None:
        return []

    async with asyncio.TaskGroup() as task_group:
        tasks = [
            task_group.create_task(
                apply_action_to_resource(
                    client,
                    resource,
                    action_semaphore,
                    act_on_resource,
                    act_on_kwargs or {},
                    tenant_name=tenant_name,
                    run_id=run_id,
                )
            )
            for resource in resources
        ]
    return [task.result() for task in tasks]


async def process_tenant(
    client: AsyncFusionClient,
    tenant: Mapping[str, str],
    tenant_semaphore: asyncio.Semaphore,
    action_semaphore: asyncio.Semaphore,
    list_resources: ListResources,
    list_kwargs: Mapping[str, Any] | None,
    act_on_resource: ActOnResource | None,
    act_on_kwargs: Mapping[str, Any] | None,
    *,
    run_id: str,
) -> TenantResult:
    """Process a single tenant: list resources and optionally apply actions.

    Orchestrates the complete workflow for one tenant:
    1. Acquires tenant semaphore to respect max concurrent tenants limit
    2. Switches to tenant context using select_tenant()
    3. Lists resources from the API
    4. Applies actions to resources (if action handler provided)
    5. Builds comprehensive result dictionary with stats and error info

    Exceptions are caught and reported in the result rather than propagated,
    allowing sibling tenants to continue processing.

    Args:
        client: Authenticated Sophos Fusion API client.
        tenant: Tenant configuration (id, name, apiHost).
        tenant_semaphore: Semaphore limiting concurrent tenant processing.
        action_semaphore: Semaphore limiting concurrent action execution.
        list_resources: Async function to list resources for a tenant.
        list_kwargs: Optional keyword arguments for list_resources().
        act_on_resource: Optional async function to apply actions to resources.
        act_on_kwargs: Optional keyword arguments for act_on_resource().
        run_id: Unique run identifier (for logging/tracking).

    Returns:
        Result dictionary containing tenant info, resources, actions, and status.
        See build_tenant_result() for detailed structure.

    """
    started_at = utc_now()
    resources: list[JSONDict] = []
    tenant_name = tenant["name"]

    async with tenant_semaphore:
        try:
            logger.info("run_id=%s tenant=%s processing started", run_id, tenant_name)
            async with client.select_tenant(tenant["id"], tenant["apiHost"]):
                resources = list(await list_resources(client, **(list_kwargs or {})) or [])
                actions = await apply_actions_to_resources(
                    client,
                    resources,
                    act_on_resource,
                    act_on_kwargs,
                    action_semaphore,
                    tenant_name=tenant_name,
                    run_id=run_id,
                )
            logger.info("run_id=%s tenant=%s processing completed", run_id, tenant_name)
            return build_tenant_result(
                tenant,
                True,
                resources=resources,
                act_on_results=actions,
                started_at=started_at,
                run_id=run_id,
            )
        except asyncio.CancelledError:
            logger.warning("run_id=%s tenant=%s processing cancelled", run_id, tenant_name)
            raise
        except Exception as exc:  # Isolate tenant failure from sibling tenants.
            logger.exception("run_id=%s tenant=%s processing failed", run_id, tenant_name)
            return build_tenant_result(
                tenant,
                False,
                error=str(exc),
                resources=resources,
                started_at=started_at,
                run_id=run_id,
            )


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
) -> list[TenantResult]:
    """Process multiple tenants concurrently with independent resource and action orchestration.

    Main orchestration function that coordinates:
    - Concurrent tenant processing with configurable limits
    - Per-tenant resource listing and optional action application
    - Global action rate limiting across all tenants
    - Comprehensive result collection and error isolation

    Workflow:
    1. Creates semaphores for tenant and action concurrency control
    2. Launches concurrent process_tenant() tasks (up to max_concurrent_tenants)
    3. Each tenant task lists resources and applies actions (up to max_concurrent_act_on)
    4. Collects results from all tenants regardless of individual failures
    5. Returns comprehensive results for reporting and tracking

    Args:
        client: Authenticated Sophos Fusion API client.
        tenants: Sequence of tenant configurations (each with id, name, apiHost).
        list_resources: Async function to list resources for a tenant.
        list_kwargs: Optional keyword arguments passed to list_resources().
        act_on_resource: Optional async function to apply actions (None = list only).
        act_on_kwargs: Optional keyword arguments passed to act_on_resource().
        max_concurrent_tenants: Maximum number of tenants to process simultaneously (default 5).
        max_concurrent_act_on: Maximum number of concurrent action executions globally (default 10).
        run_id: Optional run identifier; auto-generated if not provided.

    Returns:
        List of result dictionaries (one per tenant) containing:
            - Tenant information and configuration
            - Processing status ("failed", "partially_succeeded", "succeeded")
            - Resource listing results
            - Action execution results (if applicable)
            - Comprehensive statistics (counts and success rates)
            - Execution timing (started_at, completed_at)

    Raises:
        ValueError: If max_concurrent_tenants or max_concurrent_act_on is not positive.

    """
    _positive_int(max_concurrent_tenants, "max_concurrent_tenants")
    _positive_int(max_concurrent_act_on, "max_concurrent_act_on")

    current_run_id = run_id or uuid4().hex
    tenant_semaphore = asyncio.Semaphore(max_concurrent_tenants)
    action_semaphore = asyncio.Semaphore(max_concurrent_act_on)
    logger.info(
        "run_id=%s run started tenants=%d tenant_limit=%d global_action_limit=%d",
        current_run_id,
        len(tenants),
        max_concurrent_tenants,
        max_concurrent_act_on,
    )

    async with asyncio.TaskGroup() as task_group:
        tasks = [
            task_group.create_task(
                process_tenant(
                    client,
                    tenant,
                    tenant_semaphore,
                    action_semaphore,
                    list_resources,
                    list_kwargs,
                    act_on_resource,
                    act_on_kwargs,
                    run_id=current_run_id,
                )
            )
            for tenant in tenants
        ]

    results = [task.result() for task in tasks]
    logger.info("run_id=%s run completed", current_run_id)
    return results


def print_results(
    results: Sequence[TenantResult] | Sequence[Mapping[str, Any]],
    *,
    title: str = "MULTI-TENANT RESOURCE SUMMARY",
    resource_name: str | None = None,
    operation: str | None = None,
) -> None:
    """Print formatted summary of multi-tenant orchestration results.

    Displays a human-readable table summarizing:
    - Per-tenant processing status and resource counts
    - Action statistics (executed and failed)
    - Success/failure counts and percentages
    - Error information for failed tenants

    Operation type is auto-detected based on action counts if not provided:
    - "list": Only resource listing (no actions)
    - "list_act_on": Listing with action execution

    Args:
        results: Sequence of result dictionaries from process_all_tenants().
        title: Header title for the output (default: "MULTI-TENANT RESOURCE SUMMARY").
        resource_name: Optional resource type name (displayed in header).
        operation: Operation type to use for formatting; auto-detected if None.
            Options: "list" (listing only) or "list_act_on" (with actions).

    Side Effects:
        Prints formatted output to stdout.

    """
    print("\n" + "=" * 100)
    print(title)
    if resource_name:
        print(f"Resource: {resource_name}")
    print("=" * 100)

    for result in results:
        statistics = result["statistics"]
        status = result["status"].upper()
        tenant_name = result["tenant"]["name"]

        # Auto-detect operation type if not provided
        op_type = operation
        if op_type is None:
            op_type = "list" if statistics["act_on_count"] == 0 else "list_act_on"

        resource_info = f" | {resource_name}" if resource_name else ""

        if op_type == "list":
            # LIST only - show resource count
            print(f"[{status}] {tenant_name} | listed={statistics['resource_count']}{resource_info}")
        else:  # list_act_on
            # LIST + ACT_ON - show resources, executed, and failures
            print(
                f"[{status}] {tenant_name} | listed={statistics['resource_count']} "
                f"| executed={statistics['executed_act_on_count']} "
                f"failed={statistics['act_on_failure_count']}{resource_info}"
            )


__all__ = [
    "REQUIRED_TENANT_FIELDS",
    "ActOnResource",
    "ActionResult",
    "JSONDict",
    "ListResources",
    "TenantResult",
    "TenantStatistics",
    "apply_action_to_resource",
    "apply_actions_to_resources",
    "build_tenant_result",
    "load_tenants",
    "normalize_api_host",
    "print_results",
    "process_all_tenants",
    "process_tenant",
    "resource_id",
    "utc_now",
]
