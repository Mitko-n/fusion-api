"""Core synchronous and asynchronous Sophos Fusion clients with HTTP methods."""

from __future__ import annotations

import asyncio
import configparser
import contextvars
import logging
import re
import ssl
import threading
import time
from collections.abc import Callable, Generator, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from os import PathLike
from pathlib import Path
from types import TracebackType
from typing import Any, Final, Self
from urllib.parse import quote, urlsplit, urlunsplit

import httpx
from httpx_retries import Retry, RetryTransport

from .exceptions import (
    AuthenticationError,
    AuthorizationError,
    BadGatewayError,
    BadRequestError,
    ConflictError,
    FusionApiError,
    FusionConnectionError,
    FusionTimeoutError,
    GatewayTimeoutError,
    GraphQLError,
    InternalServerError,
    NotFoundError,
    RateLimitError,
    ServiceUnavailableError,
    TenantNotSelectedError,
    UnprocessableEntityError,
)

logger = logging.getLogger(__name__)

type ClientEventHooks = Mapping[str, Sequence[Callable[..., Any]]]

DEFAULT_TIMEOUT: Final[float] = 30.0
DEFAULT_MAX_RETRIES: Final[int] = 5
DEFAULT_MAX_PAGINATION_PAGES: Final[int] = 1000
DEFAULT_VERIFY_SSL: Final[bool] = True
AUTH_URL: Final[str] = "https://id.sophos.com/api/v2/oauth2/token"
WHOAMI_URL: Final[str] = "https://api.central.sophos.com/whoami/v1"
GLOBAL_API_HOST: Final[str] = "https://api.central.sophos.com"
GLOBAL_PATH_PREFIXES: Final[tuple[str, ...]] = (
    "/accounts/",
    "/audit/",
    "/business-automation/",
    "/licenses/",
    "/organization/",
    "/partner/",
)

_PLACEHOLDER_RE: Final[re.Pattern[str]] = re.compile(r"\{([^}/]+)\}")

_ERROR_MAP: Final[dict[int, type[FusionApiError]]] = {
    400: BadRequestError,
    401: AuthenticationError,
    403: AuthorizationError,
    404: NotFoundError,
    409: ConflictError,
    422: UnprocessableEntityError,
    429: RateLimitError,
    500: InternalServerError,
    502: BadGatewayError,
    503: ServiceUnavailableError,
    504: GatewayTimeoutError,
}


def _strip_ini_quotes(value: str | None) -> str | None:
    """Strip optional matching surrounding quotes from an INI value."""
    if value is None:
        return None
    stripped = value.strip()
    if len(stripped) >= 2 and stripped[0] == stripped[-1] and stripped[0] in ("'", '"'):
        return stripped[1:-1]
    return stripped


def _resolve_path(
    endpoint: str,
    id: str | Mapping[str, str] | Sequence[str] | None = None,
) -> str:
    """Substitute path placeholders or append resource identifier(s)."""
    placeholders = _PLACEHOLDER_RE.findall(endpoint)

    if id is None or id == "":
        if placeholders:
            raise ValueError(f"Missing path parameter(s) {placeholders} for endpoint '{endpoint}'")
        return endpoint

    if isinstance(id, Mapping):
        missing = [name for name in placeholders if name not in id]
        if missing:
            raise ValueError(f"Missing path parameter(s) {missing} for endpoint '{endpoint}'")
        return _PLACEHOLDER_RE.sub(lambda m: quote(str(id[m.group(1)]), safe=""), endpoint)

    if isinstance(id, Sequence) and not isinstance(id, (str, bytes, bytearray)):
        if not id:
            if placeholders:
                raise ValueError(f"Missing path parameter(s) {placeholders} for endpoint '{endpoint}'")
            return endpoint
        if placeholders:
            if len(id) != len(placeholders):
                raise ValueError(f"Expected {len(placeholders)} path parameter(s) for '{endpoint}', got {len(id)}")
            values = iter(quote(str(v), safe="") for v in id)
            return _PLACEHOLDER_RE.sub(lambda _m: next(values), endpoint)
        suffix = "/".join(quote(str(v), safe="") for v in id)
        return f"{endpoint.rstrip('/')}/{suffix}"

    encoded = quote(str(id), safe="")
    if placeholders:
        if len(set(placeholders)) > 1:
            raise ValueError(
                f"Endpoint '{endpoint}' requires {len(placeholders)} path parameters {placeholders}; pass a dict or sequence"
            )
        return _PLACEHOLDER_RE.sub(encoded, endpoint)
    return f"{endpoint.rstrip('/')}/{encoded}"


def _resolve_url(endpoint: str, regional_host: str, global_host: str) -> str:
    """Resolve full URL using global host for global services and regional host otherwise."""
    if endpoint.startswith(("http://", "https://")):
        return endpoint
    normalized = "/" + endpoint.lstrip("/")
    base = global_host if normalized.startswith(GLOBAL_PATH_PREFIXES) else regional_host
    return f"{base.rstrip('/')}{normalized}"


def _resolve_tenants_endpoint(endpoint: str, id_type: str | None) -> str:
    """Map context-aware '/tenants' to '/partner/v1/tenants' or '/organization/v1/tenants'."""
    if endpoint == "/tenants" or endpoint.startswith("/tenants/"):
        suffix = endpoint[len("/tenants") :]
        if id_type == "partner":
            return f"/partner/v1/tenants{suffix}"
        if id_type == "organization":
            return f"/organization/v1/tenants{suffix}"
    return endpoint


def _validate_context(endpoint: str, id_type: str | None, tenant_id: str | None) -> None:
    """Ensure the active auth/tenant context matches the target endpoint scope."""
    if not id_type or endpoint.startswith(("http://", "https://")):
        return
    normalized = "/" + endpoint.lstrip("/")
    if normalized.startswith("/partner/") and id_type != "partner":
        raise ValueError(f"Endpoint '{endpoint}' requires partner credentials (current context: '{id_type}').")
    if normalized.startswith("/organization/") and id_type != "organization":
        raise ValueError(f"Endpoint '{endpoint}' requires organization credentials (current context: '{id_type}').")
    if id_type in {"partner", "organization"} and not tenant_id and not normalized.startswith(GLOBAL_PATH_PREFIXES):
        raise TenantNotSelectedError(
            f"Endpoint '{endpoint}' requires a tenant context. "
            f"Call select_tenant(tenant_id, api_host) first when authenticated as '{id_type}'."
        )


def _clean_params(params: Mapping[str, Any] | None) -> dict[str, Any] | None:
    """Remove None values from query parameters."""
    if not params:
        return None
    cleaned = {k: v for k, v in params.items() if v is not None}
    return cleaned or None


def _extract_pagination(
    first_page: dict[str, Any],
) -> tuple[list[Any], int, str | None, bool, str | None]:
    """Extract items, total pages, nextKey cursor, uncounted numbered flag, and SIEM cursor."""
    items = list(first_page.get("items", []))
    pages_raw = first_page.get("pages")
    pages = pages_raw if isinstance(pages_raw, dict) else {}
    total_raw = pages.get("total")
    try:
        total_pages = int(total_raw) if total_raw is not None else 1
    except (ValueError, TypeError, KeyError):
        total_pages = 1
    next_key_raw = pages.get("nextKey")
    next_key = next_key_raw if isinstance(next_key_raw, str) and next_key_raw else None
    size_raw = pages.get("size")
    has_more_numbered = (
        total_raw is None
        and next_key is None
        and isinstance(pages.get("current"), int)
        and isinstance(size_raw, int)
        and size_raw > 0
        and len(items) >= size_raw
    )
    next_cursor_raw = first_page.get("next_cursor")
    siem_next_cursor = (
        next_cursor_raw
        if first_page.get("has_more") is True and isinstance(next_cursor_raw, str) and next_cursor_raw
        else None
    )
    return items, total_pages, next_key, has_more_numbered, siem_next_cursor


def _is_page_out_of_range_error(exc: BadRequestError) -> bool:
    """Return True when a 400 error indicates numbered pagination exceeded the last page."""
    detail = f"{exc.message} {exc.error or ''}".lower()
    return "page" in detail and ("exceed" in detail or "out of range" in detail)


def _resolve_ssl_verify(value: bool | str | ssl.SSLContext) -> bool | ssl.SSLContext:
    """Convert CA bundle file paths to an SSLContext to avoid httpx deprecation warnings."""
    if isinstance(value, str):
        return ssl.create_default_context(cafile=value)
    return value


def _normalize_event_hooks(
    event_hooks: ClientEventHooks | None,
) -> dict[str, list[Callable[..., Any]]] | None:
    """Copy HTTPX event hooks and reject unsupported event names."""
    if event_hooks is None:
        return None
    unknown_events = set(event_hooks) - {"request", "response"}
    if unknown_events:
        raise ValueError(f"Unsupported HTTP event hook(s): {sorted(unknown_events)}")
    return {event: list(hooks) for event, hooks in event_hooks.items()}


def _parse_retry_after(value: str | None) -> float | None:
    """Parse a numeric or RFC 9110 HTTP-date Retry-After header into non-negative seconds."""
    if not value:
        return None
    stripped = value.strip()
    if not stripped:
        return None
    try:
        return max(0.0, float(stripped))
    except ValueError:
        pass
    try:
        dt = parsedate_to_datetime(stripped)
    except (TypeError, ValueError):
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return max(0.0, (dt - datetime.now(UTC)).total_seconds())


def _raise_for_status(response: httpx.Response) -> None:
    """Map HTTP status codes to typed Fusion exceptions."""
    if not response.is_error:
        return

    try:
        body = response.json()
    except ValueError:
        body = response.text

    try:
        request_url: str | None = str(response.url)
    except RuntimeError:
        request_url = None

    message = response.reason_phrase or "API request failed"
    error = None
    code = None

    if isinstance(body, dict):
        error = body.get("error")
        message = body.get("message") or error or message
        code = body.get("code")

    exc_class = _ERROR_MAP.get(response.status_code, FusionApiError)
    if exc_class is RateLimitError:
        retry_after = _parse_retry_after(response.headers.get("retry-after"))
        raise RateLimitError(
            message,
            retry_after=retry_after,
            status_code=response.status_code,
            error=error,
            code=code,
            response_body=body,
            request_url=request_url,
        )

    raise exc_class(
        message,
        status_code=response.status_code,
        error=error,
        code=code,
        response_body=body,
        request_url=request_url,
    )


_SAFE_RETRY_METHODS: Final[frozenset[str]] = frozenset({"HEAD", "GET", "OPTIONS", "TRACE"})


def _build_retry_transport(
    max_retries: int,
    transport: httpx.BaseTransport | httpx.AsyncBaseTransport | None = None,
) -> RetryTransport:
    """Build a RetryTransport for transient responses and failures on safe methods only."""
    retry = Retry(
        total=max_retries,
        allowed_methods=_SAFE_RETRY_METHODS,
        status_forcelist={429, 502, 503, 504},
        backoff_factor=0.5,
        backoff_jitter=1.0,
        max_backoff_wait=120.0,
        respect_retry_after_header=True,
    )
    return RetryTransport(transport=transport, retry=retry)


def _parse_verify_ssl(value: str | None) -> bool | str:
    """Parse INI verify_ssl value as bool or CA bundle file path."""
    cleaned = _strip_ini_quotes(value) or ""
    if not cleaned:
        return DEFAULT_VERIFY_SSL
    lowered = cleaned.lower()
    if lowered in {"true", "1", "yes"}:
        return True
    if lowered in {"false", "0", "no"}:
        return False
    return cleaned


def _load_ini_credentials(config_path: str | PathLike[str], profile: str) -> dict[str, Any]:
    """Load client_id, client_secret, and optional timeout/max_retries/verify_ssl from an INI profile."""
    resolved_path = Path(config_path).expanduser()
    if not resolved_path.is_file():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    parser = configparser.ConfigParser()
    parser.read(resolved_path, encoding="utf-8")
    if profile not in parser:
        raise ValueError(f"Profile '{profile}' not found in {config_path}")
    section = parser[profile]
    raw_verify = section.get("verify_ssl")
    raw_timeout = _strip_ini_quotes(section.get("timeout"))
    raw_max_retries = _strip_ini_quotes(section.get("max_retries"))
    return {
        "client_id": _strip_ini_quotes(section.get("client_id")),
        "client_secret": _strip_ini_quotes(section.get("client_secret")),
        "verify_ssl": _parse_verify_ssl(raw_verify) if raw_verify is not None else None,
        "timeout": float(raw_timeout) if raw_timeout else None,
        "max_retries": int(raw_max_retries) if raw_max_retries else None,
    }


def _normalize_api_host(api_host: str, *, name: str = "api_host") -> str:
    """Normalize an HTTPS API host and reject unsafe or malformed URLs."""
    host = str(api_host).strip()
    if not host:
        raise ValueError(f"{name} cannot be empty")

    candidate = host if "://" in host else f"https://{host}"
    parsed = urlsplit(candidate)
    if parsed.scheme.lower() != "https":
        raise ValueError(f"{name} must use HTTPS")
    if not parsed.netloc:
        raise ValueError(f"{name} must include a host")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError(f"{name} must not include credentials")
    if parsed.query or parsed.fragment:
        raise ValueError(f"{name} must not include a query or fragment")

    return urlunsplit(("https", parsed.netloc, parsed.path.rstrip("/"), "", ""))


def _normalize_tenant_args(tenant_id: str, api_host: str) -> tuple[str, str]:
    """Validate and normalize tenant_id and api_host values."""
    tenant = str(tenant_id).strip()
    if not tenant:
        raise ValueError("tenant_id cannot be empty")
    return tenant, _normalize_api_host(api_host)


def _build_graphql_payload(
    query: str,
    variables: Mapping[str, Any] | None,
    operation_name: str | None,
) -> dict[str, Any]:
    """Validate and assemble a standard GraphQL POST JSON body."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("GraphQL query must be a non-empty string")
    payload: dict[str, Any] = {"query": query}
    if variables is not None:
        payload["variables"] = dict(variables)
    if operation_name is not None:
        payload["operationName"] = operation_name
    return payload


def _check_graphql_response(response: Any, *, raise_on_errors: bool) -> dict[str, Any]:
    """Validate a GraphQL response dict and optionally raise `GraphQLError` on errors."""
    if not isinstance(response, dict):
        raise GraphQLError(
            f"Expected JSON object from GraphQL endpoint, got {type(response).__name__}",
            response_body=response,
        )
    errors = response.get("errors")
    if raise_on_errors and isinstance(errors, list) and errors:
        first = errors[0]
        message = str(first.get("message")) if isinstance(first, dict) and first.get("message") else "GraphQL error"
        raise GraphQLError(message, errors=errors, data=response.get("data"), response_body=response)
    return response


def _finalize_paginated_result(
    first_page: dict[str, Any],
    items: list[Any],
    last_page: dict[str, Any],
) -> dict[str, Any]:
    """Merge aggregated items and terminal cursor metadata into a response copy."""
    result = dict(first_page)
    if "items" in result:
        result["items"] = items
    if last_page is not first_page:
        if "has_more" in last_page:
            result["has_more"] = last_page["has_more"]
        if "next_cursor" in last_page:
            result["next_cursor"] = last_page["next_cursor"]
    return result


def _pagination_driver(
    method: str,
    first_page: dict[str, Any],
    *,
    params: Mapping[str, Any] | None = None,
    data: Mapping[str, Any] | None = None,
    max_pages: int = DEFAULT_MAX_PAGINATION_PAGES,
) -> Generator[tuple[dict[str, Any], Mapping[str, Any] | None, bool], Any, dict[str, Any]]:
    """Sans-I/O pagination state machine shared by sync and async clients.

    Yields `(query, body, allow_out_of_range)` for each subsequent page request,
    receives the decoded response via `.send(page)`, and returns the merged payload.
    """
    if isinstance(max_pages, bool) or not isinstance(max_pages, int) or max_pages < 1:
        raise ValueError("max_pages must be a positive integer")

    items, total_pages, next_key, has_more_numbered, siem_next_cursor = _extract_pagination(first_page)
    param_keys = params or {}
    body_keys = data or {}
    last_page = first_page

    if total_pages > 1 and "page" not in param_keys and "page" not in body_keys:
        if total_pages > max_pages:
            raise RuntimeError(f"Pagination exceeded max_pages={max_pages}")
        query = dict(param_keys)
        for page_num in range(2, total_pages + 1):
            query["page"] = page_num
            page = yield query, data, False
            if isinstance(page, dict) and "items" in page:
                items.extend(page["items"])
    elif (
        next_key and "fromKey" not in param_keys and "pageFromKey" not in param_keys and "pageFromKey" not in body_keys
    ):
        query = dict(param_keys)
        body = dict(body_keys) if method == "POST" else None
        seen_keys: set[str] = set()
        pages_fetched = 1
        while next_key and next_key not in seen_keys:
            if pages_fetched >= max_pages:
                raise RuntimeError(f"Pagination exceeded max_pages={max_pages}")
            seen_keys.add(next_key)
            if body is not None:
                body["pageFromKey"] = next_key
            else:
                query["pageFromKey"] = next_key
            page = yield query, body, False
            pages_fetched += 1
            if not isinstance(page, dict):
                break
            items.extend(page.get("items", []))
            next_key = page.get("pages", {}).get("nextKey")
    elif siem_next_cursor and "cursor" not in param_keys and "cursor" not in body_keys:
        query = dict(param_keys)
        # Sophos SIEM rejects from_date together with cursor on subsequent requests.
        query.pop("from_date", None)
        next_cursor: str | None = siem_next_cursor
        seen_cursors: set[str] = set()
        pages_fetched = 1
        while next_cursor and next_cursor not in seen_cursors:
            if pages_fetched >= max_pages:
                raise RuntimeError(f"Pagination exceeded max_pages={max_pages}")
            seen_cursors.add(next_cursor)
            query["cursor"] = next_cursor
            page = yield query, data, False
            pages_fetched += 1
            if not isinstance(page, dict):
                break
            last_page = page
            items.extend(page.get("items", []))
            next_cursor_raw = page.get("next_cursor")
            next_cursor = (
                next_cursor_raw
                if page.get("has_more") is True and isinstance(next_cursor_raw, str) and next_cursor_raw
                else None
            )
    elif has_more_numbered and "page" not in param_keys and "page" not in body_keys:
        query = dict(param_keys)
        pages_info = first_page.get("pages", {})
        page_size = int(pages_info["size"])
        page_num = int(pages_info.get("current", 1)) + 1
        pages_fetched = 1
        while True:
            if pages_fetched >= max_pages:
                raise RuntimeError(f"Pagination exceeded max_pages={max_pages}")
            query["page"] = page_num
            page = yield query, data, True
            pages_fetched += 1
            if not isinstance(page, dict):
                break
            page_items = page.get("items") or []
            if not page_items:
                break
            items.extend(page_items)
            if len(page_items) < page_size:
                break
            page_num += 1

    return _finalize_paginated_result(first_page, items, last_page)


# =============================================================================
# SHARED SANS-I/O BASE CLIENT
# =============================================================================


class _BaseFusionClient:
    """Shared sans-I/O configuration, auth parsing, request preparation, and decoding."""

    def __init__(
        self,
        client_id: str | None = None,
        client_secret: str | None = None,
        *,
        config_path: str | PathLike[str] | None = None,
        profile: str = "tenant",
        timeout: float | None = None,
        max_retries: int | None = None,
        verify_ssl: bool | str | ssl.SSLContext | None = None,
    ) -> None:
        ini: dict[str, Any] = {}
        if config_path is not None:
            ini = _load_ini_credentials(config_path, profile)
            client_id = client_id or ini.get("client_id")
            client_secret = client_secret or ini.get("client_secret")

        if not client_id or not client_secret:
            raise ValueError("client_id and client_secret must be provided explicitly or via config file")

        resolved_timeout = (
            timeout if timeout is not None else (ini["timeout"] if ini.get("timeout") is not None else DEFAULT_TIMEOUT)
        )
        resolved_max_retries = (
            max_retries
            if max_retries is not None
            else (ini["max_retries"] if ini.get("max_retries") is not None else DEFAULT_MAX_RETRIES)
        )
        if resolved_max_retries < 0:
            raise ValueError("max_retries must be non-negative")
        resolved_verify: bool | str | ssl.SSLContext = (
            verify_ssl
            if verify_ssl is not None
            else (ini["verify_ssl"] if ini.get("verify_ssl") is not None else DEFAULT_VERIFY_SSL)
        )

        self.client_id = client_id
        self.client_secret = client_secret
        self.profile = profile
        self.timeout = resolved_timeout
        self.max_retries = resolved_max_retries
        self.verify_ssl = resolved_verify

        self._token: str | None = None
        self._token_expires_at: float = 0.0
        self._api_host: str = GLOBAL_API_HOST
        self._global_api_host: str = GLOBAL_API_HOST
        self._owner_api_host: str | None = None
        self._id_type: str | None = None
        self._tenant_id: str | None = None
        self._partner_id: str | None = None
        self._organization_id: str | None = None

    def _oauth_payload(self) -> dict[str, str]:
        return {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "scope": "token",
        }

    def _apply_token_response(self, data: Mapping[str, Any]) -> None:
        self._token = data["access_token"]
        expires_in = data.get("expires_in", 3600)
        self._token_expires_at = time.time() + expires_in - 60

    def _apply_whoami_response(self, whoami: Mapping[str, Any]) -> None:
        id_type = whoami.get("idType")
        self._id_type = id_type
        api_hosts = whoami.get("apiHosts", {})
        self._global_api_host = api_hosts.get("global", GLOBAL_API_HOST)
        match id_type:
            case "tenant":
                self._tenant_id = whoami.get("id")
                self._api_host = api_hosts.get("dataRegion", self._api_host)
            case "partner":
                self._partner_id = whoami.get("id")
                self._api_host = self._global_api_host
            case "organization":
                self._organization_id = whoami.get("id")
                self._api_host = self._global_api_host
        self._owner_api_host = self._api_host

    def get_client_type(self) -> str:
        """Get the current client scope type ('tenant', 'partner', 'organization', or 'unknown')."""
        return self._id_type or "unknown"

    def _build_headers(self, tenant_id: str | None) -> dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/json",
        }
        if tenant_id:
            headers["X-Tenant-ID"] = tenant_id
        elif self._partner_id:
            headers["X-Partner-ID"] = self._partner_id
        elif self._organization_id:
            headers["X-Organization-ID"] = self._organization_id
        return headers

    def _prepare_request(
        self,
        endpoint: str,
        tenant_id: str | None,
        api_host: str,
        req_headers: dict[str, str],
        extra_headers: Mapping[str, str] | None,
    ) -> tuple[str, str, dict[str, str]]:
        if extra_headers:
            req_headers.update(extra_headers)
        id_type = getattr(self, "_id_type", None)
        resolved_endpoint = _resolve_tenants_endpoint(endpoint, id_type)
        _validate_context(resolved_endpoint, id_type, tenant_id)
        url = _resolve_url(resolved_endpoint, api_host, self._global_api_host)
        return resolved_endpoint, url, req_headers

    @staticmethod
    def _decode_response(resp: httpx.Response) -> Any:
        _raise_for_status(resp)
        if resp.status_code == 204 or not resp.content:
            return None
        content_type = resp.headers.get("content-type", "").lower()
        if "json" in content_type or not content_type:
            try:
                return resp.json()
            except ValueError:
                return resp.text
        if content_type.startswith("text/") or "xml" in content_type:
            return resp.text
        return resp.content

    def _tenant_self_item(self) -> dict[str, Any]:
        return {
            "id": self._tenant_id,
            "apiHost": self._owner_api_host or self._api_host,
            "idType": "tenant",
        }


# =============================================================================
# SYNCHRONOUS CLIENT
# =============================================================================


@dataclass(slots=True)
class _SyncTenantContext:
    """Dual-purpose sync tenant context: works imperatively or via `with`."""

    _client: FusionClient
    _prev_tenant_id: str | None
    _prev_api_host: str

    def __enter__(self) -> FusionClient:
        return self._client

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self._client._tenant_id = self._prev_tenant_id
        self._client._api_host = self._prev_api_host


class FusionClient(_BaseFusionClient):
    """Synchronous Sophos Fusion client with declarative HTTP methods."""

    def __init__(
        self,
        client_id: str | None = None,
        client_secret: str | None = None,
        *,
        config_path: str | PathLike[str] | None = None,
        profile: str = "tenant",
        timeout: float | None = None,
        max_retries: int | None = None,
        verify_ssl: bool | str | ssl.SSLContext | None = None,
        transport: httpx.BaseTransport | None = None,
        event_hooks: ClientEventHooks | None = None,
    ) -> None:
        super().__init__(
            client_id=client_id,
            client_secret=client_secret,
            config_path=config_path,
            profile=profile,
            timeout=timeout,
            max_retries=max_retries,
            verify_ssl=verify_ssl,
        )
        base_transport = (
            transport if transport is not None else httpx.HTTPTransport(verify=_resolve_ssl_verify(self.verify_ssl))
        )
        self._client = httpx.Client(
            timeout=self.timeout,
            transport=_build_retry_transport(self.max_retries, base_transport),
            event_hooks=_normalize_event_hooks(event_hooks),
        )
        self._auth_lock = threading.Lock()
        try:
            self.authenticate()
        except Exception:
            self._client.close()
            raise

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying synchronous HTTP session."""
        self._client.close()

    def authenticate(self) -> None:
        """Authenticate via OAuth2 and resolve whoami context."""
        with self._auth_lock:
            self._authenticate()

    def _authenticate(self) -> None:
        resp = self._client.post(
            AUTH_URL,
            data=self._oauth_payload(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        _raise_for_status(resp)
        self._apply_token_response(resp.json())

        whoami_resp = self._client.get(
            WHOAMI_URL,
            headers={"Authorization": f"Bearer {self._token}"},
        )
        _raise_for_status(whoami_resp)
        self._apply_whoami_response(whoami_resp.json())

    def get_tenant_id(self) -> str | None:
        """Get the active tenant ID."""
        return self._tenant_id

    def select_tenant(self, tenant_id: str, api_host: str) -> _SyncTenantContext:
        """Switch active context to target tenant (imperatively or via `with`)."""
        tenant, host = _normalize_tenant_args(tenant_id, api_host)
        ctx = _SyncTenantContext(self, self._tenant_id, self._api_host)
        self._tenant_id = tenant
        self._api_host = host
        return ctx

    def select_owner(self) -> None:
        """Switch active context back to owner partner/organization context."""
        self._tenant_id = None
        if self._owner_api_host:
            self._api_host = self._owner_api_host

    def _get_headers(self) -> dict[str, str]:
        with self._auth_lock:
            if not self._token or time.time() >= self._token_expires_at:
                self._authenticate()
        return self._build_headers(self._tenant_id)

    def request(
        self,
        method: str,
        endpoint: str,
        *,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        headers: Mapping[str, str] | None = None,
    ) -> Any:
        """Send raw HTTP request with automatic error mapping and one-shot 401 refresh."""
        endpoint = _resolve_path(endpoint, id)
        tenant_id = getattr(self, "_tenant_id", None)
        endpoint, url, req_headers = self._prepare_request(
            endpoint,
            tenant_id,
            self._api_host,
            self._get_headers(),
            headers,
        )
        cleaned_params = _clean_params(params)
        can_refresh = bool(getattr(self, "client_id", None) and getattr(self, "client_secret", None))
        for attempt in range(2):
            try:
                resp = self._client.request(
                    method,
                    url,
                    params=cleaned_params,
                    json=json,
                    headers=req_headers,
                )
            except httpx.TimeoutException as err:
                raise FusionTimeoutError(f"Request to {endpoint} timed out: {err}", request_url=url) from err
            except httpx.HTTPError as err:
                raise FusionConnectionError(
                    f"Connection failure communicating with {endpoint}: {err}", request_url=url
                ) from err

            if resp.status_code == 401 and attempt == 0 and can_refresh:
                resp.close()
                self.authenticate()
                _, url, req_headers = self._prepare_request(
                    endpoint,
                    getattr(self, "_tenant_id", None),
                    self._api_host,
                    self._build_headers(getattr(self, "_tenant_id", None)),
                    headers,
                )
                continue
            return self._decode_response(resp)
        raise FusionApiError("Unexpected retry loop termination")  # pragma: no cover

    def _paginate(
        self,
        method: str,
        path: str,
        first_page: dict[str, Any],
        *,
        params: Mapping[str, Any] | None = None,
        data: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Aggregate numbered or cursor-paginated pages for GET or POST responses."""
        driver = _pagination_driver(method, first_page, params=params, data=data)
        page: Any = None
        while True:
            try:
                query, body, allow_out_of_range = driver.send(page)
            except StopIteration as done:
                return done.value
            try:
                page = self.request(method, path, params=query, json=body)
            except BadRequestError as exc:
                if allow_out_of_range and _is_page_out_of_range_error(exc):
                    page = None
                else:
                    raise

    def get(
        self,
        endpoint: str,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        *,
        params: Mapping[str, Any] | None = None,
        auto_paginate: bool = True,
    ) -> Any:
        """Send an HTTP GET request for a single item or paginated collection."""
        if endpoint == "/tenants" and self._id_type == "tenant":
            item = self._tenant_self_item()
            return item if id else {"items": [item]}

        path = _resolve_path(endpoint, id)
        if id:
            return self.request("GET", path, params=params)

        first_page = self.request("GET", path, params=params)
        if not auto_paginate or not isinstance(first_page, dict):
            return first_page
        return self._paginate("GET", path, first_page, params=params)

    def post(
        self,
        endpoint: str,
        data: Mapping[str, Any] | None = None,
        *,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        params: Mapping[str, Any] | None = None,
        auto_paginate: bool = False,
    ) -> Any:
        """Send an HTTP POST request, optionally auto-paginating search responses."""
        path = _resolve_path(endpoint, id)
        first_page = self.request("POST", path, params=params, json=data)
        if not auto_paginate or not isinstance(first_page, dict):
            return first_page
        return self._paginate("POST", path, first_page, params=params, data=data)

    def patch(
        self,
        endpoint: str,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        data: Mapping[str, Any] | None = None,
        *,
        params: Mapping[str, Any] | None = None,
    ) -> Any:
        """Send an HTTP PATCH request."""
        path = _resolve_path(endpoint, id)
        return self.request("PATCH", path, params=params, json=data)

    def put(
        self,
        endpoint: str,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        data: Mapping[str, Any] | None = None,
        *,
        params: Mapping[str, Any] | None = None,
    ) -> Any:
        """Send an HTTP PUT request."""
        path = _resolve_path(endpoint, id)
        return self.request("PUT", path, params=params, json=data)

    def delete(
        self,
        endpoint: str,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        *,
        params: Mapping[str, Any] | None = None,
    ) -> Any:
        """Send an HTTP DELETE request."""
        path = _resolve_path(endpoint, id)
        return self.request("DELETE", path, params=params)

    def graphql(
        self,
        endpoint: str,
        query: str,
        *,
        variables: Mapping[str, Any] | None = None,
        operation_name: str | None = None,
        raise_on_errors: bool = True,
    ) -> dict[str, Any]:
        """Execute a GraphQL operation and raise `GraphQLError` on HTTP 200 errors."""
        payload = _build_graphql_payload(query, variables, operation_name)
        response = self.post(endpoint, data=payload)
        return _check_graphql_response(response, raise_on_errors=raise_on_errors)


# =============================================================================
# ASYNCHRONOUS CLIENT
# =============================================================================


@dataclass(slots=True)
class _AsyncTenantContext:
    """Dual-purpose tenant context: works imperatively or via `async with`."""

    _client: AsyncFusionClient
    _tenant_var: contextvars.ContextVar[str | None]
    _host_var: contextvars.ContextVar[str | None]
    _tenant_token: contextvars.Token[str | None]
    _host_token: contextvars.Token[str | None]

    async def __aenter__(self) -> AsyncFusionClient:
        return self._client

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self._host_var.reset(self._host_token)
        self._tenant_var.reset(self._tenant_token)


class AsyncFusionClient(_BaseFusionClient):
    """Asynchronous Sophos Fusion client with async HTTP methods."""

    def __init__(
        self,
        client_id: str | None = None,
        client_secret: str | None = None,
        *,
        config_path: str | PathLike[str] | None = None,
        profile: str = "tenant",
        timeout: float | None = None,
        max_retries: int | None = None,
        verify_ssl: bool | str | ssl.SSLContext | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
        event_hooks: ClientEventHooks | None = None,
    ) -> None:
        super().__init__(
            client_id=client_id,
            client_secret=client_secret,
            config_path=config_path,
            profile=profile,
            timeout=timeout,
            max_retries=max_retries,
            verify_ssl=verify_ssl,
        )
        self._tenant_id_var: contextvars.ContextVar[str | None] = contextvars.ContextVar(
            f"fusion_tenant_id_{id(self)}", default=None
        )
        self._api_host_var: contextvars.ContextVar[str | None] = contextvars.ContextVar(
            f"fusion_api_host_{id(self)}", default=None
        )
        self._auth_lock = asyncio.Lock()
        base_transport = (
            transport
            if transport is not None
            else httpx.AsyncHTTPTransport(verify=_resolve_ssl_verify(self.verify_ssl))
        )
        self._client = httpx.AsyncClient(
            timeout=self.timeout,
            transport=_build_retry_transport(self.max_retries, base_transport),
            event_hooks=_normalize_event_hooks(event_hooks),
        )

    async def __aenter__(self) -> Self:
        await self.authenticate()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        await self.close()

    async def close(self) -> None:
        """Close the underlying asynchronous HTTP session."""
        await self._client.aclose()

    async def authenticate(self) -> None:
        """Authenticate asynchronously via OAuth2."""
        async with self._auth_lock:
            await self._authenticate()

    async def _authenticate(self) -> None:
        resp = await self._client.post(
            AUTH_URL,
            data=self._oauth_payload(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        _raise_for_status(resp)
        self._apply_token_response(resp.json())

        whoami_resp = await self._client.get(
            WHOAMI_URL,
            headers={"Authorization": f"Bearer {self._token}"},
        )
        _raise_for_status(whoami_resp)
        self._apply_whoami_response(whoami_resp.json())

    def _active_tenant_id(self) -> str | None:
        tid = self._tenant_id_var.get()
        return tid if tid is not None else self._tenant_id

    def _active_api_host(self) -> str:
        host = self._api_host_var.get()
        return host if host is not None else self._api_host

    def get_tenant_id(self) -> str | None:
        """Get the active tenant ID for the current async task."""
        return self._active_tenant_id()

    def select_tenant(self, tenant_id: str, api_host: str) -> _AsyncTenantContext:
        """Switch active context to target tenant (imperatively or via `async with`).

        Uses `contextvars.ContextVar` so concurrent async tasks never overwrite
        each other's `tenant_id` or `api_host`.
        """
        tenant, host = _normalize_tenant_args(tenant_id, api_host)
        tenant_token = self._tenant_id_var.set(tenant)
        host_token = self._api_host_var.set(host)
        return _AsyncTenantContext(
            self,
            self._tenant_id_var,
            self._api_host_var,
            tenant_token,
            host_token,
        )

    def select_owner(self) -> None:
        """Switch active context back to owner partner/organization context."""
        self._tenant_id_var.set(None)
        self._api_host_var.set(None)
        self._tenant_id = None
        if self._owner_api_host:
            self._api_host = self._owner_api_host

    async def _get_headers(self) -> dict[str, str]:
        async with self._auth_lock:
            if not self._token or time.time() >= self._token_expires_at:
                await self._authenticate()
        return self._build_headers(self._active_tenant_id())

    async def request(
        self,
        method: str,
        endpoint: str,
        *,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        headers: Mapping[str, str] | None = None,
    ) -> Any:
        """Send raw async HTTP request with automatic error mapping and one-shot 401 refresh."""
        endpoint = _resolve_path(endpoint, id)
        endpoint, url, req_headers = self._prepare_request(
            endpoint,
            self._active_tenant_id(),
            self._active_api_host(),
            await self._get_headers(),
            headers,
        )
        cleaned_params = _clean_params(params)
        can_refresh = bool(getattr(self, "client_id", None) and getattr(self, "client_secret", None))
        for attempt in range(2):
            try:
                resp = await self._client.request(
                    method,
                    url,
                    params=cleaned_params,
                    json=json,
                    headers=req_headers,
                )
            except httpx.TimeoutException as err:
                raise FusionTimeoutError(f"Request to {endpoint} timed out: {err}", request_url=url) from err
            except httpx.HTTPError as err:
                raise FusionConnectionError(
                    f"Connection failure communicating with {endpoint}: {err}", request_url=url
                ) from err

            if resp.status_code == 401 and attempt == 0 and can_refresh:
                await resp.aclose()
                await self.authenticate()
                _, url, req_headers = self._prepare_request(
                    endpoint,
                    self._active_tenant_id(),
                    self._active_api_host(),
                    self._build_headers(self._active_tenant_id()),
                    headers,
                )
                continue
            return self._decode_response(resp)
        raise FusionApiError("Unexpected retry loop termination")  # pragma: no cover

    async def _paginate(
        self,
        method: str,
        path: str,
        first_page: dict[str, Any],
        *,
        params: Mapping[str, Any] | None = None,
        data: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Aggregate numbered or cursor-paginated pages asynchronously."""
        driver = _pagination_driver(method, first_page, params=params, data=data)
        page: Any = None
        while True:
            try:
                query, body, allow_out_of_range = driver.send(page)
            except StopIteration as done:
                return done.value
            try:
                page = await self.request(method, path, params=query, json=body)
            except BadRequestError as exc:
                if allow_out_of_range and _is_page_out_of_range_error(exc):
                    page = None
                else:
                    raise

    async def get(
        self,
        endpoint: str,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        *,
        params: Mapping[str, Any] | None = None,
        auto_paginate: bool = True,
    ) -> Any:
        """Send an async HTTP GET request for a single item or paginated collection."""
        if endpoint == "/tenants" and self._id_type == "tenant":
            item = self._tenant_self_item()
            return item if id else {"items": [item]}

        path = _resolve_path(endpoint, id)
        if id:
            return await self.request("GET", path, params=params)

        first_page = await self.request("GET", path, params=params)
        if not auto_paginate or not isinstance(first_page, dict):
            return first_page
        return await self._paginate("GET", path, first_page, params=params)

    async def post(
        self,
        endpoint: str,
        data: Mapping[str, Any] | None = None,
        *,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        params: Mapping[str, Any] | None = None,
        auto_paginate: bool = False,
    ) -> Any:
        """Send an async HTTP POST request, optionally auto-paginating search responses."""
        path = _resolve_path(endpoint, id)
        first_page = await self.request("POST", path, params=params, json=data)
        if not auto_paginate or not isinstance(first_page, dict):
            return first_page
        return await self._paginate("POST", path, first_page, params=params, data=data)

    async def patch(
        self,
        endpoint: str,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        data: Mapping[str, Any] | None = None,
        *,
        params: Mapping[str, Any] | None = None,
    ) -> Any:
        """Send an HTTP PATCH request."""
        path = _resolve_path(endpoint, id)
        return await self.request("PATCH", path, params=params, json=data)

    async def put(
        self,
        endpoint: str,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        data: Mapping[str, Any] | None = None,
        *,
        params: Mapping[str, Any] | None = None,
    ) -> Any:
        """Send an HTTP PUT request."""
        path = _resolve_path(endpoint, id)
        return await self.request("PUT", path, params=params, json=data)

    async def delete(
        self,
        endpoint: str,
        id: str | Mapping[str, str] | Sequence[str] | None = None,
        *,
        params: Mapping[str, Any] | None = None,
    ) -> Any:
        """Send an HTTP DELETE request."""
        path = _resolve_path(endpoint, id)
        return await self.request("DELETE", path, params=params)

    async def graphql(
        self,
        endpoint: str,
        query: str,
        *,
        variables: Mapping[str, Any] | None = None,
        operation_name: str | None = None,
        raise_on_errors: bool = True,
    ) -> dict[str, Any]:
        """Execute an async GraphQL operation and raise `GraphQLError` on HTTP 200 errors."""
        payload = _build_graphql_payload(query, variables, operation_name)
        response = await self.post(endpoint, data=payload)
        return _check_graphql_response(response, raise_on_errors=raise_on_errors)


__all__ = [
    "AUTH_URL",
    "DEFAULT_MAX_PAGINATION_PAGES",
    "DEFAULT_MAX_RETRIES",
    "DEFAULT_TIMEOUT",
    "DEFAULT_VERIFY_SSL",
    "GLOBAL_API_HOST",
    "GLOBAL_PATH_PREFIXES",
    "WHOAMI_URL",
    "AsyncFusionClient",
    "FusionClient",
]
