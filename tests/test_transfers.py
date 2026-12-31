"""Tests for fusion_api.transfers helpers."""

from __future__ import annotations

import asyncio
import hashlib
from pathlib import Path

import httpx
import pytest

from fusion_api import AuthenticationError, Firewall, FusionApiError
from fusion_api.transfers import (
    S3_TAR_UPLOAD_HEADERS,
    async_download_file,
    async_poll_transaction,
    async_poll_until,
    async_upload_file,
    download_file,
    poll_transaction,
    poll_until,
    upload_file,
)


def test_download_file_streams_to_disk(tmp_path: Path) -> None:
    payload = b"tar-binary-content" * 10
    transport = httpx.MockTransport(lambda request: httpx.Response(200, content=payload))
    dest = tmp_path / "nested" / "config.tar"

    result = download_file("https://s3.example.com/config.tar", dest, chunk_size=16, transport=transport)

    assert result["status"] == "success"
    assert result["file_size"] == len(payload)
    assert dest.read_bytes() == payload


def test_async_download_file_streams_to_disk(tmp_path: Path) -> None:
    payload = b"async-tar-content" * 8
    transport = httpx.MockTransport(lambda request: httpx.Response(200, content=payload))
    dest = tmp_path / "async" / "config.tar"

    result = asyncio.run(
        async_download_file("https://s3.example.com/config.tar", dest, chunk_size=16, transport=transport)
    )

    assert result["status"] == "success"
    assert result["file_size"] == len(payload)
    assert dest.read_bytes() == payload


def test_upload_file_computes_md5_and_sends_headers(tmp_path: Path) -> None:
    src = tmp_path / "fw.tar"
    payload = b"firewall-config-tar-bytes"
    src.write_bytes(payload)
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["method"] = request.method
        captured["headers"] = dict(request.headers)
        captured["body"] = request.read()
        return httpx.Response(200)

    result = upload_file(
        "https://s3.example.com/upload",
        src,
        headers=S3_TAR_UPLOAD_HEADERS,
        chunk_size=8,
        transport=httpx.MockTransport(handler),
    )

    assert captured["method"] == "PUT"
    assert captured["body"] == payload
    headers = captured["headers"]
    assert isinstance(headers, dict)
    assert headers["x-amz-server-side-encryption"] == "AES256"
    assert headers["if-none-match"] == "*"
    assert headers["content-type"] == "application/x-tar"
    assert result == {
        "http_status_code": 200,
        "file_size": len(payload),
        "checksum_md5": hashlib.md5(payload).hexdigest(),
        "file_name": "fw.tar",
        "upload_status": "success",
    }


def test_async_upload_file_computes_md5(tmp_path: Path) -> None:
    src = tmp_path / "fw_async.tar"
    payload = b"async-firewall-config"
    src.write_bytes(payload)

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.read() == payload
        return httpx.Response(204)

    result = asyncio.run(
        async_upload_file(
            "https://s3.example.com/upload",
            src,
            headers=S3_TAR_UPLOAD_HEADERS,
            chunk_size=8,
            transport=httpx.MockTransport(handler),
        )
    )

    assert result["http_status_code"] == 204
    assert result["file_size"] == len(payload)
    assert result["checksum_md5"] == hashlib.md5(payload).hexdigest()


def test_upload_file_missing_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        upload_file("https://s3.example.com/upload", tmp_path / "missing.tar")


def test_poll_until_succeeds_and_times_out() -> None:
    states = iter([{"status": "pending"}, {"status": "started"}, {"status": "finished", "result": "success"}])
    res = poll_until(lambda: next(states), is_done=lambda r: r["status"] == "finished", interval=0.01, timeout=1.0)
    assert res["result"] == "success"

    with pytest.raises(TimeoutError):
        poll_until(
            lambda: {"status": "pending"}, is_done=lambda r: r["status"] == "finished", interval=0.01, timeout=0.03
        )


def test_async_poll_until_succeeds_and_times_out() -> None:
    states = iter([{"status": "pending"}, {"status": "finished", "result": "success"}])

    async def fetch() -> dict[str, str]:
        return next(states)

    res = asyncio.run(async_poll_until(fetch, is_done=lambda r: r["status"] == "finished", interval=0.01, timeout=1.0))
    assert res["result"] == "success"

    async def always_pending() -> dict[str, str]:
        return {"status": "pending"}

    with pytest.raises(TimeoutError):
        asyncio.run(
            async_poll_until(always_pending, is_done=lambda r: r["status"] == "finished", interval=0.01, timeout=0.03)
        )


def test_poll_until_default_status_backoff_and_max_attempts() -> None:
    states = iter([{"status": "pending"}, {"status": "started"}, {"status": "finished", "result": "success"}])
    res = poll_until(lambda: next(states), base=0.01, cap=0.05, jitter=False, timeout=1.0)
    assert res["result"] == "success"

    timeout_payload = poll_until(
        lambda: {"status": "pending"},
        base=0.01,
        cap=0.02,
        max_attempts=2,
        timeout=5.0,
        raise_on_timeout=False,
    )
    assert timeout_payload["status"] == "timeout"
    assert timeout_payload["ok"] is False
    assert timeout_payload["attempts"] == 2
    assert timeout_payload["last_status"] == "pending"


def test_poll_until_retries_transient_api_error_but_raises_auth_error() -> None:
    calls = 0

    def flaky() -> dict[str, str]:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise FusionApiError("temporary", status_code=503)
        return {"status": "finished"}

    res = poll_until(flaky, base=0.01, cap=0.02, timeout=1.0)
    assert res == {"status": "finished"}
    assert calls == 2

    def auth_fail() -> dict[str, str]:
        raise AuthenticationError("bad token", status_code=401)

    with pytest.raises(AuthenticationError):
        poll_until(auth_fail, base=0.01, cap=0.02, timeout=1.0)


def test_poll_transaction_sync_and_async() -> None:
    class DummySyncClient:
        def __init__(self) -> None:
            self.calls = 0

        def get(self, endpoint: object, **kwargs: object) -> dict[str, str]:
            self.calls += 1
            assert endpoint == Firewall.FIREWALL_TRANSACTION
            return {"status": "pending" if self.calls == 1 else "finished", "result": "success"}

    class DummyAsyncClient:
        def __init__(self) -> None:
            self.calls = 0

        async def get(self, endpoint: object, **kwargs: object) -> dict[str, str]:
            self.calls += 1
            assert endpoint == Firewall.CONFIG_TRANSACTION
            return {"status": "finished", "result": "success"}

    sync_res = poll_transaction(
        DummySyncClient(),  # type: ignore[arg-type]
        Firewall.FIREWALL_TRANSACTION,
        id={"firewallId": "fw-1", "transactionId": "tx-1"},
        base=0.01,
        cap=0.02,
    )
    assert sync_res["result"] == "success"

    async_res = asyncio.run(
        async_poll_transaction(
            DummyAsyncClient(),  # type: ignore[arg-type]
            Firewall.CONFIG_TRANSACTION,
            id={"transactionId": "tx-1"},
            base=0.01,
            cap=0.02,
        )
    )
    assert async_res["result"] == "success"


def test_async_poll_until_interrupts_hung_fetch_fn() -> None:
    async def slow_fetch() -> dict[str, str]:
        await asyncio.sleep(5.0)
        return {"status": "finished"}

    with pytest.raises(TimeoutError):
        asyncio.run(async_poll_until(slow_fetch, timeout=0.05, base=0.01, cap=0.02))

    payload = asyncio.run(async_poll_until(slow_fetch, timeout=0.05, base=0.01, cap=0.02, raise_on_timeout=False))
    assert payload["status"] == "timeout"
    assert payload["ok"] is False


def test_download_file_does_not_create_dir_on_http_error(tmp_path: Path) -> None:
    sync_dest = tmp_path / "sync_fail" / "file.bin"
    async_dest = tmp_path / "async_fail" / "file.bin"
    transport = httpx.MockTransport(lambda _req: httpx.Response(404))

    with pytest.raises(httpx.HTTPStatusError):
        download_file("https://s3.example.com/missing.tar", sync_dest, transport=transport)
    assert not sync_dest.parent.exists()

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(async_download_file("https://s3.example.com/missing.tar", async_dest, transport=transport))
    assert not async_dest.parent.exists()


def test_download_file_atomic_cleans_part_file_on_stream_error(tmp_path: Path) -> None:
    class FailingSyncStream(httpx.SyncByteStream):
        def __iter__(self):
            yield b"partial"
            raise httpx.ReadError("boom")

    class FailingAsyncStream(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield b"partial"
            raise httpx.ReadError("boom")

    sync_dest = tmp_path / "sync_err.tar"
    with pytest.raises(httpx.ReadError):
        download_file(
            "https://s3.example.com/err.tar",
            sync_dest,
            transport=httpx.MockTransport(lambda _r: httpx.Response(200, stream=FailingSyncStream())),
        )
    assert not sync_dest.exists()
    assert list(tmp_path.glob("*.part")) == []

    async_dest = tmp_path / "async_err.tar"
    with pytest.raises(httpx.ReadError):
        asyncio.run(
            async_download_file(
                "https://s3.example.com/err.tar",
                async_dest,
                transport=httpx.MockTransport(lambda _r: httpx.Response(200, stream=FailingAsyncStream())),
            )
        )
    assert not async_dest.exists()
    assert list(tmp_path.glob("*.part")) == []


def test_next_delay_exponential_without_jitter_and_fixed_interval() -> None:
    from fusion_api.transfers import _next_delay

    assert _next_delay(1.0, 1.0, 10.0, jitter=False) == 2.0
    assert _next_delay(6.0, 1.0, 10.0, jitter=False) == 10.0
    assert _next_delay(4.0, 1.5, 10.0, jitter=False, fixed_interval=True) == 1.5
