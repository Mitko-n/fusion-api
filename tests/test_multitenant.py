from __future__ import annotations

import asyncio

import pytest

from fusion_api import AsyncFusionClient, FusionApiError
from fusion_api.multitenant import (
    apply_action_to_resource,
    apply_actions_to_resources,
    build_tenant_result,
    load_tenants,
    normalize_api_host,
    print_results,
    process_all_tenants,
    process_tenant,
    resource_id,
    utc_now,
)


def _tenant(name: str = "tenant") -> dict[str, str]:
    return {"id": name, "name": name, "apiHost": "api.example.com"}


def test_tenant_helpers_validate_and_normalize(tmp_path) -> None:
    assert normalize_api_host(" api.example.com/ ") == "https://api.example.com"
    assert normalize_api_host("https://api.example.com/") == "https://api.example.com"
    assert normalize_api_host("HTTPS://api.example.com/") == "https://api.example.com"
    with pytest.raises(ValueError, match="cannot be empty"):
        normalize_api_host(" ")
    with pytest.raises(ValueError, match="must use HTTPS"):
        normalize_api_host("http://api.example.com")
    with pytest.raises(ValueError, match="must use HTTPS"):
        normalize_api_host("HTTP://api.example.com")
    with pytest.raises(ValueError, match="include a host"):
        normalize_api_host("https://")

    assert resource_id({"id": "id-1"}) == "id-1"
    assert resource_id({"resourceId": 2}) == "2"
    with pytest.raises(ValueError, match="valid id"):
        resource_id({"id": " "})
    assert utc_now().endswith("Z")

    tenants_file = tmp_path / "tenants.csv"
    tenants_file.write_text("id,name,apiHost\n t-1 , One , api.example.com/\n", encoding="utf-8")
    assert load_tenants(tenants_file) == [{"id": "t-1", "name": "One", "apiHost": "https://api.example.com"}]

    tenants_file.write_text("id,name\n1,One\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing columns"):
        load_tenants(tenants_file)
    tenants_file.write_text("id,name,apiHost\n1,,api.example.com\n", encoding="utf-8")
    with pytest.raises(ValueError, match="row 2 missing values"):
        load_tenants(tenants_file)
    tenants_file.write_text("id,name,apiHost\n1,One\n", encoding="utf-8")
    with pytest.raises(ValueError, match="row 2 missing values"):
        load_tenants(tenants_file)
    tenants_file.write_text("id,name,apiHost\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no tenants found"):
        load_tenants(tenants_file)


def test_build_tenant_result_reports_action_statistics() -> None:
    actions = [
        {"success": False, "outcome": "invalid_resource", "executed": False},
        {"success": True, "outcome": "succeeded", "executed": True},
        {"success": False, "outcome": "failed", "executed": True},
    ]
    result = build_tenant_result(
        _tenant(),
        True,
        resources=[{"id": "resource-1"}],
        act_on_results=actions,
        started_at="start",
        completed_at="end",
        run_id="run",
    )
    assert result["status"] == "partially_succeeded"
    assert result["success"] is False
    assert result["statistics"] == {
        "resource_count": 1,
        "act_on_count": 3,
        "executed_act_on_count": 2,
        "act_on_success_count": 1,
        "act_on_failure_count": 2,
    }

    failed = build_tenant_result(_tenant(), False, error="listing failed")
    assert failed["status"] == "failed"
    assert failed["error"] == "listing failed"
    succeeded = build_tenant_result(_tenant(), True)
    assert succeeded["status"] == "succeeded"
    assert succeeded["completed_at"].endswith("Z")


def test_apply_action_reports_success_invalid_resource_and_errors() -> None:
    async def run() -> None:
        client = AsyncFusionClient("id", "secret")
        semaphore = asyncio.Semaphore(1)

        async def success(_client, resource, **kwargs):
            return {"done": resource["id"], "option": kwargs["option"]}

        async def api_error(_client, _resource, **_kwargs):
            raise FusionApiError("API failed", status_code=503)

        async def unexpected_error(_client, _resource, **_kwargs):
            raise RuntimeError("unexpected")

        try:
            result = await apply_action_to_resource(
                client, {"id": "r-1"}, semaphore, success, {"option": True}, tenant_name="t", run_id="run"
            )
            assert result["success"] is True
            assert result["response"] == {"done": "r-1", "option": True}
            assert result["act_on_kwargs"] == {"option": True}
            assert "planned_act_on_kwargs" not in result
            assert result["executed"] is True

            invalid = await apply_action_to_resource(
                client, {"name": "missing-id"}, semaphore, success, {}, tenant_name="t", run_id="run"
            )
            assert invalid["success"] is False
            assert invalid["executed"] is False
            assert invalid["outcome"] == "invalid_resource"

            api_failure = await apply_action_to_resource(
                client, {"id": "r-2"}, semaphore, api_error, {}, tenant_name="t", run_id="run"
            )
            assert api_failure["status_code"] == 503
            assert api_failure["outcome"] == "failed"

            unexpected = await apply_action_to_resource(
                client, {"id": "r-3"}, semaphore, unexpected_error, {}, tenant_name="t", run_id="run"
            )
            assert unexpected["error"] == "unexpected"
            assert unexpected["success"] is False
        finally:
            await client.close()

    asyncio.run(run())


def test_apply_actions_respects_concurrency_and_optional_handler() -> None:
    async def run() -> None:
        client = AsyncFusionClient("id", "secret")
        resources = [{"id": str(index)} for index in range(5)]
        semaphore = asyncio.Semaphore(2)
        active = 0
        peak = 0

        async def action(_client, resource, **_kwargs):
            nonlocal active, peak
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0)
            active -= 1
            return {"id": resource["id"]}

        try:
            assert (
                await apply_actions_to_resources(client, resources, None, None, semaphore, tenant_name="t", run_id="r")
                == []
            )
            results = await apply_actions_to_resources(
                client, resources, action, {}, semaphore, tenant_name="t", run_id="r"
            )
            assert len(results) == 5
            assert all(item["success"] for item in results)
            assert peak <= 2
        finally:
            await client.close()

    asyncio.run(run())


def test_process_tenant_success_failure_and_cancellation() -> None:
    async def run() -> None:
        client = AsyncFusionClient("id", "secret")
        client._id_type = "partner"
        tenants = [_tenant("ok"), _tenant("bad")]

        async def list_resources(_client, **_kwargs):
            if _client.get_tenant_id() == "bad":
                raise RuntimeError("tenant listing failed")
            return [{"id": "resource-1"}]

        tenant_semaphore = asyncio.Semaphore(2)
        action_semaphore = asyncio.Semaphore(1)
        try:
            success = await process_tenant(
                client,
                tenants[0],
                tenant_semaphore,
                action_semaphore,
                list_resources,
                None,
                None,
                None,
                run_id="run",
            )
            failure = await process_tenant(
                client,
                tenants[1],
                tenant_semaphore,
                action_semaphore,
                list_resources,
                None,
                None,
                None,
                run_id="run",
            )
            assert success["status"] == "succeeded"
            assert success["items"] == [{"id": "resource-1"}]
            assert failure["status"] == "failed"
            assert failure["error"] == "tenant listing failed"
            assert client.get_tenant_id() is None

            started = asyncio.Event()

            async def blocked(_client, **_kwargs) -> list[dict[str, object]]:
                started.set()
                await asyncio.Event().wait()
                return []

            task = asyncio.create_task(
                process_tenant(
                    client,
                    tenants[0],
                    tenant_semaphore,
                    action_semaphore,
                    blocked,
                    None,
                    None,
                    None,
                    run_id="run",
                )
            )
            await started.wait()
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            assert client.get_tenant_id() is None
        finally:
            await client.close()

    asyncio.run(run())


def test_process_all_tenants_validates_limits_and_collects_partial_results() -> None:
    async def run() -> None:
        client = AsyncFusionClient("id", "secret")
        client._id_type = "partner"

        async def list_resources(_client, **_kwargs):
            tenant_id = _client.get_tenant_id()
            if tenant_id == "bad":
                raise RuntimeError("offline")
            return [{"id": f"{tenant_id}-resource"}]

        try:
            with pytest.raises(ValueError, match="max_concurrent_tenants"):
                await process_all_tenants(client, [], list_resources=list_resources, max_concurrent_tenants=0)
            with pytest.raises(ValueError, match="max_concurrent_act_on"):
                await process_all_tenants(client, [], list_resources=list_resources, max_concurrent_act_on=0)
            results = await process_all_tenants(
                client,
                [_tenant("one"), _tenant("bad"), _tenant("two")],
                list_resources=list_resources,
                max_concurrent_tenants=2,
                max_concurrent_act_on=1,
                run_id="fixed-run",
            )
            assert [result["tenant"]["id"] for result in results] == ["one", "bad", "two"]
            assert [result["status"] for result in results] == ["succeeded", "failed", "succeeded"]
            assert all(result["run_id"] == "fixed-run" for result in results)
        finally:
            await client.close()

    asyncio.run(run())


def test_print_results_formats_summary(capsys) -> None:
    print_results(
        [build_tenant_result(_tenant("one"), True, resources=[{"id": "r"}])],
        title="Report",
        resource_name="Endpoints",
    )
    output = capsys.readouterr().out
    assert "Report" in output
    assert "Resource: Endpoints" in output
    assert "[SUCCEEDED] one | listed=1 | Endpoints" in output
