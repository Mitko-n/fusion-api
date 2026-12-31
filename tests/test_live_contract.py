from __future__ import annotations

import os

import pytest

from fusion_api import Endpoint, FusionClient


@pytest.mark.live
def test_live_tenant_endpoint_read() -> None:
    if os.environ.get("FUSION_RUN_LIVE_TESTS") != "1":
        pytest.skip("Set FUSION_RUN_LIVE_TESTS=1 to enable live contract tests.")

    config_path = os.environ.get("FUSION_CONFIG_PATH", ".credentials/config.ini")
    profile = os.environ.get("FUSION_PROFILE", "tenant")
    with FusionClient(config_path=config_path, profile=profile) as client:
        if client.get_client_type() in {"partner", "organization"}:
            tenant_id = os.environ.get("FUSION_LIVE_TENANT_ID")
            api_host = os.environ.get("FUSION_LIVE_API_HOST")
            if not tenant_id or not api_host:
                pytest.fail("Partner/organization live tests require FUSION_LIVE_TENANT_ID and FUSION_LIVE_API_HOST.")
            client.select_tenant(tenant_id, api_host)

        response = client.get(Endpoint.ENDPOINTS, params={"pageSize": 1}, auto_paginate=False)
        assert isinstance(response, dict)
        assert isinstance(response.get("items"), list)
