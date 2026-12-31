"""Unit and smoke tests for the fusion_api package."""

from pathlib import Path

from fusion_api import (
    AccountHealthCheck,
    Accounts,
    AuthenticationError,
    BadRequestError,
    BusinessAutomation,
    CloudSecurity,
    Common,
    Detections,
    Endpoint,
    Firewall,
    FusionApiError,
    FusionClient,
    Licensing,
    Mobile,
    NotFoundError,
    RateLimitError,
    Siem,
    Switch,
    TenantNotSelectedError,
    UserActivityVerification,
    WebFiltering,
    WiFi,
)
from fusion_api.client import _clean_params, _resolve_path, _resolve_url


def test_resolve_path_parameter_substitution() -> None:
    # Path template substitution
    path = _resolve_path(Endpoint.ISOLATION, "endpoint-123")
    assert path == "/endpoint/v1/endpoints/endpoint-123/isolation"
    assert (
        _resolve_path(Endpoint.MAINTENANCE_MODE, "endpoint-123")
        == "/endpoint/v1/endpoints/endpoint-123/maintenance-mode"
    )

    # Standard collection path appending
    path_plain = _resolve_path(Endpoint.ENDPOINTS, "endpoint-123")
    assert path_plain == "/endpoint/v1/endpoints/endpoint-123"

    # No ID returns base path
    assert _resolve_path(Endpoint.ENDPOINTS) == "/endpoint/v1/endpoints"


def test_clean_params() -> None:
    params = {"pageSize": 50, "empty": None, "active": True}
    cleaned = _clean_params(params)
    assert cleaned == {"pageSize": 50, "active": True}
    assert _clean_params(None) is None


def test_endpoints_enum_values() -> None:
    assert Accounts.ACCESS_TOKENS == "/accounts/v1/access-tokens"
    assert Accounts.ACCESS_TOKEN_DETAIL == "/accounts/v1/access-tokens/{tokenId}"
    assert CloudSecurity.PROFILES == "/cloud-security/v1/profiles"
    assert CloudSecurity.PROFILE_DETAIL == "/cloud-security/v1/profiles/{profileId}"
    assert CloudSecurity.PROFILE_DEFAULT_CONTENTS == "/cloud-security/v1/profiles/default-contents"
    assert Licensing.LICENSES == "/licenses/v1/licenses"
    assert Licensing.FIREWALLS == "/licenses/v1/licenses/firewalls"
    assert Endpoint.ENDPOINTS == "/endpoint/v1/endpoints"
    assert Endpoint.MAINTENANCE_MODE == "/endpoint/v1/endpoints/{endpointId}/maintenance-mode"
    assert Endpoint.DOWNLOADS_HELM_VALUES == "/endpoint/v1/downloads/helm/values"
    assert Endpoint.GROUP_ENDPOINTS_BULK == "/endpoint/v1/endpoint-groups/endpoints"
    assert Firewall.FIREWALLS == "/firewall/v1/firewalls"
    assert Common.ALERTS == "/common/v1/alerts"
    assert AccountHealthCheck.HEALTH_CHECK == "/account-health-check/v1/health-check"
    assert Detections.DETECTIONS == "/detections/v1/detections"


def test_exceptions_hierarchy() -> None:
    assert issubclass(AuthenticationError, FusionApiError)
    assert issubclass(NotFoundError, FusionApiError)
    assert issubclass(RateLimitError, FusionApiError)

    rl = RateLimitError("Too Many Requests", retry_after=15.5)
    assert rl.retry_after == 15.5
    assert rl.status_code == 429


def test_client_tenant_selection() -> None:
    import threading

    client = FusionClient.__new__(FusionClient)
    client._auth_lock = threading.Lock()
    client._token = "fake"
    client._token_expires_at = 9999999999.0
    client._id_type = "partner"
    client._partner_id = "partner-1"
    client._tenant_id = None
    client._organization_id = None
    client._api_host = "https://api.central.sophos.com"
    client._owner_api_host = "https://api.central.sophos.com"

    assert client.get_client_type() == "partner"
    assert client.get_tenant_id() is None

    client.select_tenant("t-123", "https://api-us01.central.sophos.com")
    assert client.get_tenant_id() == "t-123"
    assert client._api_host == "https://api-us01.central.sophos.com"

    headers = client._get_headers()
    assert headers["X-Tenant-ID"] == "t-123"
    assert "X-Partner-ID" not in headers

    client.select_owner()
    assert client.get_tenant_id() is None
    assert client._api_host == "https://api.central.sophos.com"
    headers_owner = client._get_headers()
    assert "X-Tenant-ID" not in headers_owner
    assert headers_owner["X-Partner-ID"] == "partner-1"


def test_resolve_url_global_vs_regional() -> None:
    regional = "https://api-eu01.central.sophos.com"
    global_host = "https://api.central.sophos.com"

    # Global services always route to global_host
    assert (
        _resolve_url("/audit/v1/audit-events", regional, global_host)
        == "https://api.central.sophos.com/audit/v1/audit-events"
    )
    assert (
        _resolve_url("/partner/v1/tenants", regional, global_host)
        == "https://api.central.sophos.com/partner/v1/tenants"
    )
    assert (
        _resolve_url("/organization/v1/tenants", regional, global_host)
        == "https://api.central.sophos.com/organization/v1/tenants"
    )
    assert (
        _resolve_url("/business-automation/v1/quotes", regional, global_host)
        == "https://api.central.sophos.com/business-automation/v1/quotes"
    )
    assert (
        _resolve_url(Accounts.ACCESS_TOKENS, regional, global_host)
        == "https://api.central.sophos.com/accounts/v1/access-tokens"
    )
    assert (
        _resolve_url(Licensing.LICENSES, regional, global_host) == "https://api.central.sophos.com/licenses/v1/licenses"
    )

    # Regional services route to regional_host
    assert (
        _resolve_url("/endpoint/v1/endpoints", regional, global_host)
        == "https://api-eu01.central.sophos.com/endpoint/v1/endpoints"
    )
    assert (
        _resolve_url(CloudSecurity.PROFILES, regional, global_host)
        == "https://api-eu01.central.sophos.com/cloud-security/v1/profiles"
    )
    assert (
        _resolve_url("/firewall/v1/firewalls", regional, global_host)
        == "https://api-eu01.central.sophos.com/firewall/v1/firewalls"
    )

    # Full URLs are preserved as-is
    assert (
        _resolve_url("https://api.taegis.sophos.com/graphql", regional, global_host)
        == "https://api.taegis.sophos.com/graphql"
    )


def test_http_methods_dispatch_real_verbs() -> None:
    calls: list[tuple[str, str, dict | None, object]] = []

    class DummyClient(FusionClient):
        def __init__(self) -> None:
            pass

        def request(self, method: str, endpoint: str, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
            calls.append((method, endpoint, dict(params) if params else None, json))
            return {"ok": True}

    client = DummyClient()
    client.get(Endpoint.ENDPOINTS, "ep-1", params={"fields": "id"})
    client.post(Endpoint.ISOLATION, {"enabled": True}, id="ep-1")
    client.patch(Endpoint.POLICY_DETAIL, "pol-1", {"enabled": False})
    client.put(Endpoint.POLICY_DETAIL, "pol-1", {"enabled": True})
    client.delete(Endpoint.POLICY_DETAIL, "pol-1")

    assert calls == [
        ("GET", "/endpoint/v1/endpoints/ep-1", {"fields": "id"}, None),
        ("POST", "/endpoint/v1/endpoints/ep-1/isolation", None, {"enabled": True}),
        ("PATCH", "/endpoint/v1/policies/pol-1", None, {"enabled": False}),
        ("PUT", "/endpoint/v1/policies/pol-1", None, {"enabled": True}),
        ("DELETE", "/endpoint/v1/policies/pol-1", None, None),
    ]


def test_resolve_path_multi_placeholders() -> None:
    import pytest

    # Dict mapping
    assert (
        _resolve_path(
            Endpoint.GROUP_ENDPOINT_DETAIL,
            {"groupId": "grp-1", "endpointId": "ep-2"},
        )
        == "/endpoint/v1/endpoint-groups/grp-1/endpoints/ep-2"
    )
    # Sequence positional mapping
    assert (
        _resolve_path(Common.USER_GROUP_MEMBERSHIP, ("user-1", "grp-2"))
        == "/common/v1/directory/users/user-1/groups/grp-2"
    )
    # Missing key raises ValueError
    with pytest.raises(ValueError):
        _resolve_path(Endpoint.GROUP_ENDPOINT_DETAIL, {"groupId": "grp-1"})
    # Single string on multi-placeholder raises ValueError
    with pytest.raises(ValueError):
        _resolve_path(Endpoint.GROUP_ENDPOINT_DETAIL, "only-one")
    # Omitting id on a parameterized endpoint raises ValueError
    with pytest.raises(ValueError):
        _resolve_path(Endpoint.ISOLATION)


def test_binary_and_text_responses() -> None:
    import threading

    import httpx

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/cert"):
            return httpx.Response(
                200, content=b"\x30\x82\x01\x0a", headers={"content-type": "application/octet-stream"}
            )
        return httpx.Response(200, text="plain-text", headers={"content-type": "text/plain"})

    client = FusionClient.__new__(FusionClient)
    client._auth_lock = threading.Lock()
    client._token = "fake"
    client._token_expires_at = 9999999999.0
    client._tenant_id = None
    client._partner_id = None
    client._organization_id = None
    client._api_host = "https://api-eu01.central.sophos.com"
    client._global_api_host = "https://api.central.sophos.com"
    client._client = httpx.Client(transport=httpx.MockTransport(handler))

    assert client.get("/email/v1/smime/ca/internal/cert") == b"\x30\x82\x01\x0a"
    assert client.get("/endpoint/v1/downloads/info") == "plain-text"


def test_post_auto_paginate() -> None:
    calls: list[dict] = []

    class DummyClient(FusionClient):
        def __init__(self) -> None:
            pass

        def request(self, method: str, endpoint: str, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
            calls.append(dict(json or {}))
            if len(calls) == 1:
                return {"items": [{"id": "1"}], "pages": {"nextKey": "cursor-2"}}
            return {"items": [{"id": "2"}], "pages": {}}

    client = DummyClient()
    res = client.post(Common.ALERTS_SEARCH, data={"severity": ["high"]}, auto_paginate=True)
    assert res["items"] == [{"id": "1"}, {"id": "2"}]
    assert calls == [{"severity": ["high"]}, {"severity": ["high"], "pageFromKey": "cursor-2"}]


def test_new_domain_enums() -> None:
    assert BusinessAutomation.QUOTES == "/business-automation/v1/quotes"
    assert Mobile.DEVICES == "/mobile/v1/devices"
    assert Switch.TASKS == "/switch/v1/tasks"
    assert UserActivityVerification.ATTESTATIONS == "/user-activity-verification/v1/attestations"
    assert WiFi.MAC_FILTERING == "/wifi/v1/settings/mac-filtering"


def test_get_cursor_pagination_uses_page_from_key() -> None:
    param_calls: list[dict] = []

    class DummyClient(FusionClient):
        def __init__(self) -> None:
            pass

        def request(self, method: str, endpoint: str, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
            param_calls.append(dict(params or {}))
            if len(param_calls) == 1:
                return {"items": [{"id": "1"}], "pages": {"nextKey": "cur-2"}}
            return {"items": [{"id": "2"}], "pages": {"nextKey": "cur-2"}}

    client = DummyClient()
    res = client.get("/audit/v1/audit-events", params={"startDate": "2026-11-01T00:00:00Z"})
    assert res["items"] == [{"id": "1"}, {"id": "2"}]
    assert param_calls == [
        {"startDate": "2026-11-01T00:00:00Z"},
        {"startDate": "2026-11-01T00:00:00Z", "pageFromKey": "cur-2"},
    ]


def test_get_numbered_pagination_without_total() -> None:
    page_calls: list[int | None] = []

    class DummyClient(FusionClient):
        def __init__(self) -> None:
            pass

        def request(self, method: str, endpoint: str, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
            p = (params or {}).get("page")
            page_calls.append(p)
            if p is None:
                return {"items": [{"id": "1"}, {"id": "2"}], "pages": {"current": 1, "size": 2}}
            if p == 2:
                return {"items": [{"id": "3"}], "pages": {"current": 2, "size": 2}}
            return {"items": [], "pages": {"current": p, "size": 2}}

    client = DummyClient()
    res = client.get("/partner/v1/tenants", params={"fields": "id"})
    assert [x["id"] for x in res["items"]] == ["1", "2", "3"]
    assert page_calls == [None, 2]


def test_pagination_stops_when_cursor_repeats() -> None:
    calls: list[dict] = []

    class DummyClient(FusionClient):
        def __init__(self) -> None:
            pass

        def request(self, method: str, endpoint: str, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
            calls.append(dict(params or {}))
            return {"items": [{"id": str(len(calls))}], "pages": {"nextKey": "same-cursor"}}

    result = DummyClient().get(Endpoint.ENDPOINTS)
    assert result["items"] == [{"id": "1"}, {"id": "2"}]
    assert len(calls) == 2


def test_post_cursor_pagination_does_not_mutate_input() -> None:
    bodies: list[dict] = []

    class DummyClient(FusionClient):
        def __init__(self) -> None:
            pass

        def request(self, method: str, endpoint: str, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
            bodies.append(dict(json or {}))
            if len(bodies) == 1:
                return {"items": [{"id": "1"}], "pages": {"nextKey": "cursor-2"}}
            return {"items": [{"id": "2"}], "pages": {}}

    payload = {"severity": ["high"]}
    result = DummyClient().post(Common.ALERTS_SEARCH, data=payload, auto_paginate=True)

    assert result["items"] == [{"id": "1"}, {"id": "2"}]
    assert payload == {"severity": ["high"]}
    assert bodies == [{"severity": ["high"]}, {"severity": ["high"], "pageFromKey": "cursor-2"}]


def test_async_cursor_pagination_and_graphql_endpoint() -> None:
    import asyncio

    import httpx

    from fusion_api import AsyncFusionClient, GraphQL

    async def run() -> None:
        page_calls: list[dict] = []

        class DummyAsyncClient(AsyncFusionClient):
            def __init__(self) -> None:
                pass

            async def request(self, method, endpoint, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
                page_calls.append(dict(params or {}))
                if len(page_calls) == 1:
                    return {"items": [{"id": "1"}], "pages": {"nextKey": "cursor-2"}}
                return {"items": [{"id": "2"}], "pages": {}}

        dummy = DummyAsyncClient()
        result = await dummy.get(Endpoint.ENDPOINTS)
        assert result["items"] == [{"id": "1"}, {"id": "2"}]
        assert page_calls == [{}, {"pageFromKey": "cursor-2"}]

        def handler(request: httpx.Request) -> httpx.Response:
            assert str(request.url) == "https://api.taegis.sophos.com/graphql"
            return httpx.Response(200, json={"data": {"ok": True}})

        client = AsyncFusionClient(
            "client-id",
            "client-secret",
            transport=httpx.MockTransport(handler),
            max_retries=0,
        )
        client._token = "token"
        client._token_expires_at = 9999999999.0
        client._id_type = "tenant"
        try:
            assert await client.post(GraphQL.TAEGIS, data={"query": "{ __typename }"}) == {"data": {"ok": True}}
        finally:
            await client.close()

    asyncio.run(run())


def test_async_request_maps_connection_errors() -> None:
    import asyncio

    import httpx
    import pytest

    from fusion_api import AsyncFusionClient, FusionConnectionError

    async def run() -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectError("offline", request=request)

        client = AsyncFusionClient(
            "client-id",
            "client-secret",
            transport=httpx.MockTransport(handler),
            max_retries=0,
        )
        client._token = "token"
        client._token_expires_at = 9999999999.0
        client._id_type = "tenant"
        try:
            with pytest.raises(FusionConnectionError, match="Connection failure"):
                await client.get(Endpoint.ENDPOINTS, auto_paginate=False)
        finally:
            await client.close()

    asyncio.run(run())


def test_custom_sync_transport_is_used_for_auth_and_requests() -> None:
    import httpx

    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        if str(request.url) == "https://id.sophos.com/api/v2/oauth2/token":
            return httpx.Response(200, json={"access_token": "token", "expires_in": 3600})
        if str(request.url) == "https://api.central.sophos.com/whoami/v1":
            return httpx.Response(200, json={"idType": "tenant", "id": "tenant-1"})
        return httpx.Response(200, json={"items": []})

    with FusionClient("client-id", "client-secret", transport=httpx.MockTransport(handler)) as client:
        assert client.get(Endpoint.ENDPOINTS, auto_paginate=False) == {"items": []}

    assert seen == [
        "https://id.sophos.com/api/v2/oauth2/token",
        "https://api.central.sophos.com/whoami/v1",
        "https://api.central.sophos.com/endpoint/v1/endpoints",
    ]


def test_sync_token_refresh_is_single_flight() -> None:
    import threading
    import time
    from concurrent.futures import ThreadPoolExecutor

    client = FusionClient.__new__(FusionClient)
    client._auth_lock = threading.Lock()
    client._token = "expired"
    client._token_expires_at = 0.0
    client._tenant_id = "tenant-1"
    client._partner_id = None
    client._organization_id = None
    refreshes = 0

    def authenticate() -> None:
        nonlocal refreshes
        refreshes += 1
        time.sleep(0.02)
        client._token = "refreshed"
        client._token_expires_at = time.time() + 3600

    client._authenticate = authenticate
    with ThreadPoolExecutor(max_workers=8) as executor:
        headers = list(executor.map(lambda _: client._get_headers(), range(16)))

    assert refreshes == 1
    assert all(header["Authorization"] == "Bearer refreshed" for header in headers)


def test_async_custom_transport_is_used_for_auth_and_requests() -> None:
    import asyncio

    import httpx

    from fusion_api import AsyncFusionClient

    async def run() -> None:
        seen: list[str] = []

        def handler(request: httpx.Request) -> httpx.Response:
            seen.append(str(request.url))
            if str(request.url) == "https://id.sophos.com/api/v2/oauth2/token":
                return httpx.Response(200, json={"access_token": "token", "expires_in": 3600})
            if str(request.url) == "https://api.central.sophos.com/whoami/v1":
                return httpx.Response(200, json={"idType": "tenant", "id": "tenant-1"})
            return httpx.Response(200, json={"items": []})

        async with AsyncFusionClient(
            "client-id",
            "client-secret",
            transport=httpx.MockTransport(handler),
        ) as client:
            assert await client.get(Endpoint.ENDPOINTS, auto_paginate=False) == {"items": []}

        assert seen == [
            "https://id.sophos.com/api/v2/oauth2/token",
            "https://api.central.sophos.com/whoami/v1",
            "https://api.central.sophos.com/endpoint/v1/endpoints",
        ]

    asyncio.run(run())


def test_async_token_refresh_is_single_flight() -> None:
    import asyncio
    import time

    from fusion_api import AsyncFusionClient

    async def run() -> None:
        client = AsyncFusionClient("client-id", "client-secret")
        client._token = "expired"
        client._token_expires_at = 0.0
        client._tenant_id = "tenant-1"
        refreshes = 0

        async def authenticate() -> None:
            nonlocal refreshes
            refreshes += 1
            await asyncio.sleep(0.02)
            client._token = "refreshed"
            client._token_expires_at = time.time() + 3600

        client._authenticate = authenticate
        try:
            headers = await asyncio.gather(*(client._get_headers() for _ in range(16)))
            assert refreshes == 1
            assert all(header["Authorization"] == "Bearer refreshed" for header in headers)
        finally:
            await client.close()

    asyncio.run(run())


def test_validate_context_requires_tenant_for_regional_endpoints() -> None:
    import pytest

    from fusion_api import Tenancy
    from fusion_api.client import _validate_context

    # Tenant context can call tenant-scoped endpoints, but not partner/organization endpoints
    _validate_context(Endpoint.ENDPOINTS, "tenant", "t-1")
    with pytest.raises(ValueError, match="partner credentials"):
        _validate_context(Tenancy.PARTNER_TENANTS, "tenant", "t-1")
    with pytest.raises(ValueError, match="organization credentials"):
        _validate_context(Tenancy.ORGANIZATION_TENANTS, "tenant", "t-1")

    # Partner/Organization without selected tenant can call their own endpoints, not tenant endpoints
    _validate_context(Tenancy.PARTNER_TENANTS, "partner", None)
    _validate_context(Tenancy.ORGANIZATION_TENANTS, "organization", None)
    assert issubclass(TenantNotSelectedError, FusionApiError)
    with pytest.raises(TenantNotSelectedError, match="select_tenant"):
        _validate_context(Endpoint.ENDPOINTS, "partner", None)
    with pytest.raises(TenantNotSelectedError, match="select_tenant"):
        _validate_context(Endpoint.ENDPOINTS, "organization", None)

    # Partner/Organization WITH selected tenant can call tenant endpoints
    _validate_context(Endpoint.ENDPOINTS, "partner", "t-1")
    _validate_context(Endpoint.ENDPOINTS, "organization", "t-1")


def test_tenancy_tenants_context_routing() -> None:
    from fusion_api import Tenancy
    from fusion_api.client import _resolve_tenants_endpoint

    assert _resolve_tenants_endpoint(Tenancy.TENANTS, "partner") == "/partner/v1/tenants"
    assert _resolve_tenants_endpoint(Tenancy.TENANTS, "organization") == "/organization/v1/tenants"
    assert _resolve_tenants_endpoint(f"{Tenancy.TENANTS}/t-1", "partner") == "/partner/v1/tenants/t-1"

    client = FusionClient.__new__(FusionClient)
    client._id_type = "tenant"
    client._tenant_id = "t-99"
    client._api_host = "https://api-eu01.central.sophos.com"
    client._owner_api_host = "https://api-eu01.central.sophos.com"

    res = client.get(Tenancy.TENANTS)
    assert res == {"items": [{"id": "t-99", "apiHost": "https://api-eu01.central.sophos.com", "idType": "tenant"}]}
    assert client.get(Tenancy.TENANTS, id="t-99") == {
        "id": "t-99",
        "apiHost": "https://api-eu01.central.sophos.com",
        "idType": "tenant",
    }


def test_async_select_tenant_context_isolation() -> None:
    import asyncio
    import time

    import httpx

    from fusion_api import AsyncFusionClient

    async def _run() -> None:
        observed: list[tuple[str, str, str | None]] = []

        def handler(request: httpx.Request) -> httpx.Response:
            observed.append(
                (request.headers.get("X-Tenant-ID", ""), str(request.url), request.headers.get("X-Partner-ID"))
            )
            return httpx.Response(200, json={"items": []})

        client = AsyncFusionClient(client_id="id", client_secret="secret", profile="partner")
        client._client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        client._token = "tok"
        client._token_expires_at = time.time() + 3600
        client._id_type = "partner"
        client._partner_id = "partner-1"
        client._owner_api_host = "https://api.central.sophos.com"

        async def worker(tid: str, host: str, delay: float) -> tuple[str | None, str | None]:
            async with client.select_tenant(tid, host):
                await asyncio.sleep(delay)
                active_before = client.get_tenant_id()
                await client.get(Endpoint.ENDPOINTS, auto_paginate=False)
                await asyncio.sleep(delay)
                active_after = client.get_tenant_id()
                return active_before, active_after

        try:
            r1, r2 = await asyncio.gather(
                worker("tenant-a", "https://api-eu01.central.sophos.com", 0.02),
                worker("tenant-b", "https://api-us01.central.sophos.com", 0.01),
            )
            assert r1 == ("tenant-a", "tenant-a")
            assert r2 == ("tenant-b", "tenant-b")
            assert client.get_tenant_id() is None
            assert ("tenant-a", "https://api-eu01.central.sophos.com/endpoint/v1/endpoints", None) in observed
            assert ("tenant-b", "https://api-us01.central.sophos.com/endpoint/v1/endpoints", None) in observed
        finally:
            await client.close()

    asyncio.run(_run())


def test_async_select_tenant_imperative_compat() -> None:
    import asyncio
    import time

    import pytest

    from fusion_api import AsyncFusionClient

    async def _run() -> None:
        client = AsyncFusionClient(client_id="id", client_secret="secret", profile="partner")
        client._id_type = "partner"
        client._partner_id = "partner-1"
        client._token = "tok"
        client._token_expires_at = time.time() + 3600
        client._owner_api_host = "https://api.central.sophos.com"

        try:
            with pytest.raises(ValueError, match="must use HTTPS"):
                client.select_tenant("tenant-insecure", "http://api.example.com")

            client.select_tenant("tenant-normalized", "HTTPS://api-eu01.central.sophos.com/")
            assert client._active_api_host() == "https://api-eu01.central.sophos.com"

            client.select_tenant("tenant-1", "https://api-eu01.central.sophos.com")
            assert client.get_tenant_id() == "tenant-1"
            assert client._active_api_host() == "https://api-eu01.central.sophos.com"

            client.select_owner()
            assert client.get_tenant_id() is None
            assert client._active_api_host() == "https://api.central.sophos.com"
        finally:
            await client.close()

    asyncio.run(_run())


def test_sync_rate_limit_retries_with_retry_after() -> None:
    import threading

    import httpx
    import pytest

    from fusion_api import RateLimitError
    from fusion_api.client import DEFAULT_MAX_RETRIES, _build_retry_transport

    attempts = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            return httpx.Response(429, headers={"Retry-After": "0"}, json={"error": "TooManyRequests"})
        return httpx.Response(200, json={"items": [{"id": "ok"}]})

    client = FusionClient.__new__(FusionClient)
    client._auth_lock = threading.Lock()
    client._client = httpx.Client(
        transport=_build_retry_transport(DEFAULT_MAX_RETRIES, transport=httpx.MockTransport(handler))
    )
    client._token = "tok"
    client._token_expires_at = 9999999999.0
    client._id_type = "tenant"
    client._tenant_id = "t-1"
    client._api_host = "https://api-eu01.central.sophos.com"
    client._global_api_host = "https://api.central.sophos.com"
    client.max_retries = DEFAULT_MAX_RETRIES

    assert client.max_retries == 5
    assert client.get(Endpoint.ENDPOINTS, auto_paginate=False) == {"items": [{"id": "ok"}]}
    assert attempts == 3

    # Exhausting max_retries raises RateLimitError
    attempts = 0

    def always_429(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        return httpx.Response(429, headers={"Retry-After": "0"}, json={"error": "TooManyRequests"})

    client._client = httpx.Client(transport=_build_retry_transport(1, transport=httpx.MockTransport(always_429)))
    with pytest.raises(RateLimitError):
        client.get(Endpoint.ENDPOINTS, auto_paginate=False)
    assert attempts == 2


def test_async_rate_limit_retries_with_retry_after() -> None:
    import asyncio
    import time

    import httpx

    from fusion_api import AsyncFusionClient
    from fusion_api.client import DEFAULT_MAX_RETRIES, _build_retry_transport

    async def _run() -> None:
        attempts = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                return httpx.Response(429, headers={"Retry-After": "0"}, json={"error": "TooManyRequests"})
            return httpx.Response(200, json={"status": "acknowledged"})

        client = AsyncFusionClient(client_id="id", client_secret="secret", profile="tenant")
        client._client = httpx.AsyncClient(
            transport=_build_retry_transport(DEFAULT_MAX_RETRIES, transport=httpx.MockTransport(handler))
        )
        client._token = "tok"
        client._token_expires_at = time.time() + 3600
        client._id_type = "tenant"
        client._tenant_id = "t-1"
        client._api_host = "https://api-eu01.central.sophos.com"

        try:
            assert client.max_retries == 5
            res = await client.get(Endpoint.ENDPOINTS, auto_paginate=False)
            assert res == {"status": "acknowledged"}
            assert attempts == 2
        finally:
            await client.close()

    asyncio.run(_run())


def test_async_client_event_hooks_observe_request_and_response() -> None:
    import asyncio
    import time

    import httpx

    from fusion_api import AsyncFusionClient

    async def _run() -> None:
        observed: list[tuple[str, str | int]] = []

        async def on_request(request: httpx.Request) -> None:
            observed.append(("request", request.method))

        async def on_response(response: httpx.Response) -> None:
            observed.append(("response", response.status_code))

        client = AsyncFusionClient(
            client_id="id",
            client_secret="secret",
            transport=httpx.MockTransport(lambda request: httpx.Response(200, json={"items": []})),
            event_hooks={"request": [on_request], "response": [on_response]},
        )
        client._token = "tok"
        client._token_expires_at = time.time() + 3600
        client._id_type = "tenant"
        client._tenant_id = "t-1"
        client._api_host = "https://api-eu01.central.sophos.com"

        try:
            assert await client.get(Endpoint.ENDPOINTS, auto_paginate=False) == {"items": []}
        finally:
            await client.close()

        assert observed == [("request", "GET"), ("response", 200)]

    asyncio.run(_run())

    import pytest

    with pytest.raises(ValueError, match="Unsupported HTTP event hook"):
        AsyncFusionClient(client_id="id", client_secret="secret", event_hooks={"invalid": [lambda _: None]})

    with pytest.raises(ValueError, match="Unsupported HTTP event hook"):
        FusionClient(
            client_id="id",
            client_secret="secret",
            transport=httpx.MockTransport(lambda _r: httpx.Response(200, json={})),
            event_hooks={"invalid": [lambda _: None]},
        )


def test_fusion_retry_policy_is_safe_methods_only_with_explicit_jitter() -> None:
    import httpx

    from fusion_api.client import _build_retry_transport

    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.method)
        return httpx.Response(429, headers={"Retry-After": "0"}, json={"error": "TooManyRequests"})

    transport = _build_retry_transport(2, transport=httpx.MockTransport(handler))
    retry = transport.retry
    assert retry.backoff_factor == 0.5
    assert retry.backoff_jitter == 1.0
    assert retry.max_backoff_wait == 120.0
    assert "GET" in retry.allowed_methods
    assert "POST" not in retry.allowed_methods

    with httpx.Client(transport=transport) as client:
        response = client.post("https://example.test/action", json={"action": "apply"})
    assert response.status_code == 429
    assert calls == ["POST"]


def test_ini_config_validation_and_overrides(tmp_path: Path) -> None:
    import asyncio

    import pytest

    from fusion_api import AsyncFusionClient

    missing_file = tmp_path / "missing.ini"
    with pytest.raises(FileNotFoundError, match="Config file not found"):
        FusionClient(config_path=missing_file)
    with pytest.raises(FileNotFoundError, match="Config file not found"):
        AsyncFusionClient(config_path=missing_file)

    ini_file = tmp_path / "config.ini"
    ini_file.write_text(
        "[tenant]\nclient_id = ini-id\nclient_secret = ini-secret\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Profile 'partner' not found"):
        AsyncFusionClient(config_path=ini_file, profile="partner")

    async_client = AsyncFusionClient(
        client_secret="override-secret",
        config_path=ini_file,
        profile="tenant",
    )
    assert async_client.client_id == "ini-id"
    assert async_client.client_secret == "override-secret"
    asyncio.run(async_client.close())


def test_endpoint_restore_routes() -> None:
    import threading

    import httpx

    seen: list[tuple[str, str, bytes]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path, request.content))
        return httpx.Response(202, json={"status": "accepted"})

    client = FusionClient.__new__(FusionClient)
    client._auth_lock = threading.Lock()
    client._client = httpx.Client(transport=httpx.MockTransport(handler))
    client._token = "tok"
    client._token_expires_at = 9999999999.0
    client._id_type = "tenant"
    client._tenant_id = "t-1"
    client._api_host = "https://api-eu01.central.sophos.com"
    client._global_api_host = "https://api.central.sophos.com"
    client.max_retries = 0

    ep_id = "00000000-0000-0000-0000-000000000102"
    assert client.post(Endpoint.ENDPOINT_RESTORE, id=ep_id) == {"status": "accepted"}
    assert client.post(Endpoint.ENDPOINTS_RESTORE, data={"ids": [ep_id]}) == {"status": "accepted"}
    assert seen[0][0] == "POST"
    assert seen[0][1] == f"/endpoint/v1/endpoints/{ep_id}/restore"
    assert seen[1][0] == "POST"
    assert seen[1][1] == "/endpoint/v1/endpoints/restore"
    assert ep_id.encode() in seen[1][2]


def test_get_siem_cursor_pagination() -> None:
    param_calls: list[dict] = []

    class DummyClient(FusionClient):
        def __init__(self) -> None:
            pass

        def request(self, method: str, endpoint: str, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
            param_calls.append(dict(params or {}))
            if len(param_calls) == 1:
                return {"items": [{"id": "1"}], "has_more": True, "next_cursor": "cur-2"}
            if len(param_calls) == 2:
                return {"items": [{"id": "2"}], "has_more": True, "next_cursor": "cur-3"}
            return {"items": [{"id": "3"}], "has_more": False, "next_cursor": "cur-final"}

    query_params = {"limit": 1000, "from_date": 1700000000}
    result = DummyClient().get(Siem.EVENTS, params=query_params)

    assert result["items"] == [{"id": "1"}, {"id": "2"}, {"id": "3"}]
    assert result["has_more"] is False
    assert result["next_cursor"] == "cur-final"
    assert query_params == {"limit": 1000, "from_date": 1700000000}
    assert param_calls == [
        {"limit": 1000, "from_date": 1700000000},
        {"limit": 1000, "cursor": "cur-2"},
        {"limit": 1000, "cursor": "cur-3"},
    ]


def test_get_siem_pagination_stops_on_repeated_cursor_and_respects_explicit_cursor() -> None:
    calls: list[dict] = []

    class DummyClient(FusionClient):
        def __init__(self) -> None:
            pass

        def request(self, method: str, endpoint: str, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
            calls.append(dict(params or {}))
            return {"items": [{"id": str(len(calls))}], "has_more": True, "next_cursor": "same-cursor"}

    result = DummyClient().get(Siem.ALERTS, params={"limit": 1000})
    assert result["items"] == [{"id": "1"}, {"id": "2"}]
    assert len(calls) == 2

    calls.clear()
    explicit = DummyClient().get(Siem.ALERTS, params={"limit": 1000, "cursor": "existing"})
    assert explicit["items"] == [{"id": "1"}]
    assert len(calls) == 1


def test_async_siem_cursor_pagination() -> None:
    import asyncio

    from fusion_api import AsyncFusionClient

    async def run() -> None:
        param_calls: list[dict] = []

        class DummyAsyncClient(AsyncFusionClient):
            def __init__(self) -> None:
                pass

            async def request(self, method, endpoint, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
                param_calls.append(dict(params or {}))
                if len(param_calls) == 1:
                    return {"items": [{"id": "a1"}], "has_more": True, "next_cursor": "cur-2"}
                return {"items": [{"id": "a2"}], "has_more": False, "next_cursor": "cur-end"}

        result = await DummyAsyncClient().get(Siem.ALERTS, params={"limit": 1000, "from_date": 1700000000})
        assert result["items"] == [{"id": "a1"}, {"id": "a2"}]
        assert result["has_more"] is False
        assert result["next_cursor"] == "cur-end"
        assert param_calls == [
            {"limit": 1000, "from_date": 1700000000},
            {"limit": 1000, "cursor": "cur-2"},
        ]

    asyncio.run(run())


def test_get_numbered_pagination_stops_when_page_exceeds_available() -> None:
    import pytest

    calls: list[int | None] = []

    class DummyClient(FusionClient):
        def __init__(self) -> None:
            pass

        def request(self, method: str, endpoint: str, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
            page = (params or {}).get("page")
            calls.append(page)
            if page is None:
                return {"items": [{"id": "p1"}, {"id": "p2"}], "pages": {"current": 1, "size": 2, "maxSize": 100}}
            raise BadRequestError(
                "Requested page exceeds available pages", status_code=400, error="badRequest", code="400"
            )

    result = DummyClient().get(WebFiltering.PROFILES)
    assert result["items"] == [{"id": "p1"}, {"id": "p2"}]
    assert calls == [None, 2]

    class OtherErrorClient(FusionClient):
        def __init__(self) -> None:
            pass

        def request(self, method: str, endpoint: str, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
            page = (params or {}).get("page")
            if page is None:
                return {"items": [{"id": "p1"}, {"id": "p2"}], "pages": {"current": 1, "size": 2, "maxSize": 100}}
            raise BadRequestError("Invalid filter parameter", status_code=400, error="badRequest", code="400")

    with pytest.raises(BadRequestError, match="Invalid filter parameter"):
        OtherErrorClient().get(WebFiltering.PROFILES)


def test_async_numbered_pagination_stops_when_page_exceeds_available() -> None:
    import asyncio

    from fusion_api import AsyncFusionClient

    async def run() -> None:
        calls: list[int | None] = []

        class DummyAsyncClient(AsyncFusionClient):
            def __init__(self) -> None:
                pass

            async def request(self, method, endpoint, *, id=None, params=None, json=None, headers=None):  # type: ignore[override]
                page = (params or {}).get("page")
                calls.append(page)
                if page is None:
                    return {"items": [{"id": "p1"}, {"id": "p2"}], "pages": {"current": 1, "size": 2, "maxSize": 100}}
                raise BadRequestError(
                    "Requested page exceeds available pages",
                    status_code=400,
                    error="badRequest",
                    code="400",
                )

        result = await DummyAsyncClient().get(WebFiltering.PROFILES)
        assert result["items"] == [{"id": "p1"}, {"id": "p2"}]
        assert calls == [None, 2]

    asyncio.run(run())


def test_fusion_safe_retry_policy_no_5xx_on_mutating_post() -> None:
    import threading

    import httpx
    import pytest

    from fusion_api import BadGatewayError
    from fusion_api.client import _build_retry_transport

    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.method)
        if request.method == "GET" and seen.count("GET") == 1:
            return httpx.Response(503, headers={"Retry-After": "0"}, json={"error": "ServiceUnavailable"})
        if request.method == "POST":
            return httpx.Response(502, headers={"Retry-After": "0"}, json={"error": "BadGateway"})
        return httpx.Response(200, json={"items": []})

    client = FusionClient.__new__(FusionClient)
    client._auth_lock = threading.Lock()
    client._client = httpx.Client(transport=_build_retry_transport(2, transport=httpx.MockTransport(handler)))
    client._token = "tok"
    client._token_expires_at = 9999999999.0
    client._id_type = "tenant"
    client._tenant_id = "t-1"
    client._api_host = "https://api-eu01.central.sophos.com"
    client._global_api_host = "https://api.central.sophos.com"

    assert client.get(Endpoint.ENDPOINTS, auto_paginate=False) == {"items": []}
    with pytest.raises(BadGatewayError):
        client.post(Endpoint.ENDPOINTS, data={"ok": True})
    assert seen == ["GET", "GET", "POST"]


def test_fusion_verify_ssl_and_ini_and_init_session_cleanup(tmp_path) -> None:
    import httpx
    import pytest

    from fusion_api import AsyncFusionClient, AuthenticationError

    cfg = tmp_path / "config.ini"
    cfg.write_text("[tenant]\nclient_id = cid\nclient_secret = csec\nverify_ssl = false\n", encoding="utf-8")

    closed = False

    def fail_auth(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "invalid_client", "message": "bad creds"})

    class TrackingTransport(httpx.MockTransport):
        def close(self) -> None:
            nonlocal closed
            closed = True
            super().close()

    with pytest.raises(AuthenticationError):
        FusionClient(config_path=cfg, transport=TrackingTransport(fail_auth))
    assert closed is True

    # Async client accepts verify_ssl directly and from INI
    ac = AsyncFusionClient(config_path=cfg)
    assert ac.verify_ssl is False
    ac2 = AsyncFusionClient(
        client_id="cid",
        client_secret="csec",
        verify_ssl="/path/to/ca.pem",
        transport=httpx.MockTransport(fail_auth),
    )
    assert ac2.verify_ssl == "/path/to/ca.pem"


def test_fusion_sync_and_async_401_single_refresh_retry() -> None:
    import asyncio

    import httpx
    import pytest

    from fusion_api import AsyncFusionClient, AuthenticationError

    # Sync: 401 -> refresh once -> 200
    auth_calls = 0
    api_calls = 0

    def sync_handler(request: httpx.Request) -> httpx.Response:
        nonlocal auth_calls, api_calls
        if "oauth2/token" in str(request.url):
            auth_calls += 1
            return httpx.Response(200, json={"access_token": f"tok-{auth_calls}", "expires_in": 3600})
        if "whoami" in str(request.url):
            return httpx.Response(
                200,
                json={
                    "id": "t-1",
                    "idType": "tenant",
                    "apiHosts": {"dataRegion": "https://api-eu01.central.sophos.com"},
                },
            )
        api_calls += 1
        if request.headers.get("Authorization") == "Bearer tok-1":
            return httpx.Response(401, json={"error": "unauthorized", "message": "expired"})
        return httpx.Response(200, json={"ok": True})

    with FusionClient(client_id="cid", client_secret="csec", transport=httpx.MockTransport(sync_handler)) as client:
        assert client.get(Endpoint.ENDPOINTS, auto_paginate=False) == {"ok": True}
    assert auth_calls == 2
    assert api_calls == 2

    # Async: 401 -> refresh once -> 401 again raises AuthenticationError (no loop)
    async def _run_async() -> None:
        a_auth = 0
        a_api = 0

        def async_handler(request: httpx.Request) -> httpx.Response:
            nonlocal a_auth, a_api
            if "oauth2/token" in str(request.url):
                a_auth += 1
                return httpx.Response(200, json={"access_token": f"atok-{a_auth}", "expires_in": 3600})
            if "whoami" in str(request.url):
                return httpx.Response(
                    200,
                    json={
                        "id": "t-1",
                        "idType": "tenant",
                        "apiHosts": {"dataRegion": "https://api-eu01.central.sophos.com"},
                    },
                )
            a_api += 1
            return httpx.Response(401, json={"error": "unauthorized", "message": "revoked"})

        async with AsyncFusionClient(
            client_id="cid", client_secret="csec", transport=httpx.MockTransport(async_handler)
        ) as aclient:
            with pytest.raises(AuthenticationError):
                await aclient.get(Endpoint.ENDPOINTS, auto_paginate=False)
        assert a_auth == 2
        assert a_api == 2

    asyncio.run(_run_async())


def test_pagination_driver_enforces_max_pages() -> None:
    import pytest

    from fusion_api.client import _pagination_driver

    # Uncounted numbered loop
    d1 = _pagination_driver("GET", {"items": [{"id": 1}], "pages": {"current": 1, "size": 1}}, max_pages=2)
    next(d1)
    with pytest.raises(RuntimeError, match="max_pages=2"):
        d1.send({"items": [{"id": 2}]})

    # Cursor loop
    d2 = _pagination_driver("GET", {"items": [{"id": 1}], "pages": {"nextKey": "k1"}}, max_pages=2)
    next(d2)
    with pytest.raises(RuntimeError, match="max_pages=2"):
        d2.send({"items": [{"id": 2}], "pages": {"nextKey": "k2"}})

    # Numbered total_pages > max_pages
    d3 = _pagination_driver("GET", {"items": [], "pages": {"total": 5}}, max_pages=2)
    with pytest.raises(RuntimeError, match="max_pages=2"):
        next(d3)

    # Invalid max_pages
    with pytest.raises(ValueError, match="positive integer"):
        next(_pagination_driver("GET", {"items": []}, max_pages=0))


def test_sync_and_async_graphql_helper_and_error() -> None:
    import asyncio
    import json

    import httpx
    import pytest

    from fusion_api import AsyncFusionClient, GraphQLError

    seen_bodies: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if "oauth2/token" in str(request.url):
            return httpx.Response(200, json={"access_token": "tok", "expires_in": 3600})
        if "whoami" in str(request.url):
            return httpx.Response(
                200,
                json={
                    "id": "t-1",
                    "idType": "tenant",
                    "apiHosts": {"dataRegion": "https://api-eu01.central.sophos.com"},
                },
            )
        body = json.loads(request.content)
        seen_bodies.append(body)
        if body.get("operationName") == "FailOp":
            return httpx.Response(200, json={"data": {"partial": True}, "errors": [{"message": "bad field"}]})
        return httpx.Response(200, json={"data": {"ok": True}})

    with FusionClient(client_id="cid", client_secret="csec", transport=httpx.MockTransport(handler)) as client:
        ok = client.graphql("/cases/v2/graphql", "query Ok($x: Int) { ok }", variables={"x": 1}, operation_name="Ok")
        assert ok == {"data": {"ok": True}}
        assert seen_bodies[-1] == {"query": "query Ok($x: Int) { ok }", "variables": {"x": 1}, "operationName": "Ok"}

        with pytest.raises(GraphQLError, match="bad field") as exc_info:
            client.graphql("/cases/v2/graphql", "query FailOp { x }", operation_name="FailOp")
        assert exc_info.value.errors == [{"message": "bad field"}]
        assert exc_info.value.data == {"partial": True}

        raw = client.graphql("/cases/v2/graphql", "query FailOp { x }", operation_name="FailOp", raise_on_errors=False)
        assert raw["errors"] == [{"message": "bad field"}]

        with pytest.raises(ValueError, match="non-empty string"):
            client.graphql("/cases/v2/graphql", "   ")

    async def _run() -> None:
        async with AsyncFusionClient(
            client_id="cid", client_secret="csec", transport=httpx.MockTransport(handler)
        ) as aclient:
            res = await aclient.graphql("/cases/v2/graphql", "query { ok }")
            assert res == {"data": {"ok": True}}
            with pytest.raises(GraphQLError, match="bad field"):
                await aclient.graphql("/cases/v2/graphql", "query FailOp { x }", operation_name="FailOp")

    asyncio.run(_run())


def test_sync_select_tenant_context_manager() -> None:
    import pytest

    client = FusionClient.__new__(FusionClient)
    client._id_type = "partner"
    client._tenant_id = None
    client._api_host = "https://api.central.sophos.com"
    client._owner_api_host = "https://api.central.sophos.com"

    with client.select_tenant("t-1", "https://api-eu01.central.sophos.com") as scoped:
        assert scoped is client
        assert client.get_tenant_id() == "t-1"
        assert client._api_host == "https://api-eu01.central.sophos.com"
        with client.select_tenant("t-2", "https://api-us01.central.sophos.com"):
            assert client.get_tenant_id() == "t-2"
        assert client.get_tenant_id() == "t-1"
    assert client.get_tenant_id() is None
    assert client._api_host == "https://api.central.sophos.com"

    with (
        pytest.raises(RuntimeError, match="boom"),
        client.select_tenant("t-err", "https://api-eu02.central.sophos.com"),
    ):
        assert client.get_tenant_id() == "t-err"
        raise RuntimeError("boom")
    assert client.get_tenant_id() is None

    # Imperative call remains backwards-compatible
    client.select_tenant("t-imp", "https://api-eu03.central.sophos.com")
    assert client.get_tenant_id() == "t-imp"


def test_request_id_resolution_protocol_error_and_json_fallback() -> None:
    import asyncio
    import contextvars
    import threading

    import httpx
    import pytest

    from fusion_api import AsyncFusionClient, FusionConnectionError

    seen_paths: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_paths.append(request.url.path)
        if request.url.path.endswith("/ep-1"):
            return httpx.Response(200, json={"id": "ep-1"})
        if request.url.path.endswith("/bad-json"):
            return httpx.Response(200, text="not-json", headers={"content-type": "application/json"})
        if request.url.path.endswith("/no-ctype"):
            return httpx.Response(200, content=b'{"ok": true}')
        raise httpx.RemoteProtocolError("server disconnected", request=request)

    def _init_sync() -> FusionClient:
        c = FusionClient.__new__(FusionClient)
        c._auth_lock = threading.Lock()
        c._client = httpx.Client(transport=httpx.MockTransport(handler))
        c._token = "tok"
        c._token_expires_at = 9999999999.0
        c._id_type = "tenant"
        c._tenant_id = "t-1"
        c._api_host = "https://api-eu01.central.sophos.com"
        c._global_api_host = "https://api.central.sophos.com"
        return c

    client = _init_sync()
    assert client.request("GET", "/endpoint/v1/endpoints/{id}", id="ep-1") == {"id": "ep-1"}
    assert client.request("GET", "/endpoint/v1/bad-json") == "not-json"
    assert client.request("GET", "/endpoint/v1/no-ctype") == {"ok": True}
    with pytest.raises(FusionConnectionError):
        client.request("GET", "/endpoint/v1/proto-err")
    assert seen_paths[0] == "/endpoint/v1/endpoints/ep-1"

    async def _run_async() -> None:
        ac = AsyncFusionClient.__new__(AsyncFusionClient)
        ac._tenant_id_var = contextvars.ContextVar("tid_test", default=None)
        ac._api_host_var = contextvars.ContextVar("host_test", default=None)
        ac._auth_lock = asyncio.Lock()
        ac._client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        ac._token = "tok"
        ac._token_expires_at = 9999999999.0
        ac._id_type = "tenant"
        ac._tenant_id = "t-1"
        ac._api_host = "https://api-eu01.central.sophos.com"
        ac._global_api_host = "https://api.central.sophos.com"
        try:
            assert await ac.request("GET", "/endpoint/v1/endpoints/{id}", id="ep-1") == {"id": "ep-1"}
            with pytest.raises(FusionConnectionError):
                await ac.request("GET", "/endpoint/v1/proto-err")
        finally:
            await ac.close()

    asyncio.run(_run_async())


def test_ini_timeout_max_retries_ssl_and_error_metadata(tmp_path) -> None:
    import ssl
    import threading
    import warnings
    from datetime import UTC, datetime, timedelta
    from email.utils import format_datetime

    import httpx
    import pytest

    from fusion_api import AsyncFusionClient, FusionConnectionError, FusionTimeoutError, RateLimitError

    cfg = tmp_path / "fusion.ini"
    cfg.write_text(
        "[tenant]\nclient_id = cid\nclient_secret = csec\ntimeout = 12.5\nmax_retries = 2\nverify_ssl = false\n",
        encoding="utf-8",
    )
    ac = AsyncFusionClient(config_path=cfg)
    assert ac.timeout == 12.5
    assert ac.max_retries == 2
    assert ac.verify_ssl is False

    ac_override = AsyncFusionClient(config_path=cfg, timeout=5.0, max_retries=0, verify_ssl=True)
    assert ac_override.timeout == 5.0
    assert ac_override.max_retries == 0
    assert ac_override.verify_ssl is True

    ca_file = ssl.get_default_verify_paths().cafile
    if ca_file:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", DeprecationWarning)
            AsyncFusionClient(client_id="cid", client_secret="csec", verify_ssl=ca_file)
        assert not [w for w in caught if issubclass(w.category, DeprecationWarning) and "httpx" in (w.filename or "")]

    future_http_date = format_datetime(datetime.now(UTC) + timedelta(seconds=60), usegmt=True)

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/rate"):
            return httpx.Response(429, headers={"Retry-After": future_http_date}, json={"message": "slow"})
        if request.url.path.endswith("/timeout"):
            raise httpx.ReadTimeout("timed out", request=request)
        raise httpx.ConnectError("refused", request=request)

    client = FusionClient.__new__(FusionClient)
    client._auth_lock = threading.Lock()
    client._client = httpx.Client(transport=httpx.MockTransport(handler))
    client._token = "tok"
    client._token_expires_at = 9999999999.0
    client._id_type = "tenant"
    client._tenant_id = "t-1"
    client._api_host = "https://api-eu01.central.sophos.com"
    client._global_api_host = "https://api.central.sophos.com"

    with pytest.raises(RateLimitError) as rl:
        client.request("GET", "/endpoint/v1/rate")
    assert rl.value.retry_after is not None and rl.value.retry_after > 0
    assert rl.value.request_url == "https://api-eu01.central.sophos.com/endpoint/v1/rate"

    with pytest.raises(FusionTimeoutError) as to:
        client.request("GET", "/endpoint/v1/timeout")
    assert to.value.request_url == "https://api-eu01.central.sophos.com/endpoint/v1/timeout"

    with pytest.raises(FusionConnectionError) as ce:
        client.request("GET", "/endpoint/v1/conn")
    assert ce.value.request_url == "https://api-eu01.central.sophos.com/endpoint/v1/conn"
