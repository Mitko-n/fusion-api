"""Pre-signed file transfer and transaction polling helpers for Sophos Fusion APIs."""

from __future__ import annotations

import asyncio
import contextlib
import hashlib
import os
import random
import ssl
import tempfile
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Collection, Iterator, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, TypedDict, Unpack, overload

import httpx

from .client import _resolve_ssl_verify
from .exceptions import AuthenticationError, AuthorizationError, FusionApiError

if TYPE_CHECKING:
    from .client import AsyncFusionClient, FusionClient

DEFAULT_CHUNK_SIZE = 1024 * 1024
DEFAULT_TIMEOUT = 300.0
DEFAULT_DONE_STATUSES: tuple[str, ...] = ("finished", "succeeded", "completed")
DEFAULT_FAILED_STATUSES: tuple[str, ...] = ("failed", "cancelled", "error", "timedout")

S3_TAR_UPLOAD_HEADERS: dict[str, str] = {
    "x-amz-server-side-encryption": "AES256",
    "If-None-Match": "*",
    "Content-Type": "application/x-tar",
}


class DownloadResult(TypedDict):
    """Structured result returned by `download_file()` and `async_download_file()`."""

    download_path: str
    file_size: int
    status: Literal["success"]


class UploadResult(TypedDict):
    """Structured result returned by `upload_file()` and `async_upload_file()`."""

    http_status_code: int
    file_size: int
    checksum_md5: str
    file_name: str
    upload_status: Literal["success"]


class PollTimeoutResult(TypedDict):
    """Structured timeout payload returned when `raise_on_timeout=False`."""

    status: Literal["timeout"]
    ok: Literal[False]
    attempts: int
    last_status: str
    error: str | None


class PollOptions(TypedDict, total=False):
    """Keyword options forwarded from `poll_transaction()` / `async_poll_transaction()`."""

    is_done: Callable[[Any], bool] | None
    done_statuses: Collection[str]
    failed_statuses: Collection[str]
    timeout: float
    max_attempts: int | None
    base: float
    cap: float
    jitter: bool
    interval: float | None
    retry_api_errors: bool
    raise_on_timeout: bool


def _validate_positive(value: float, name: str) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be positive, got {value}")


def _resolve_polling_params(
    *,
    timeout: float,
    max_attempts: int | None,
    base: float,
    cap: float,
    interval: float | None,
) -> tuple[float, float]:
    _validate_positive(timeout, "timeout")
    if max_attempts is not None and max_attempts <= 0:
        raise ValueError(f"max_attempts must be positive, got {max_attempts}")
    effective_base = interval if interval is not None else base
    _validate_positive(effective_base, "base")
    effective_cap = max(cap, effective_base) if interval is not None else cap
    _validate_positive(effective_cap, "cap")
    if effective_cap < effective_base:
        raise ValueError(f"cap ({effective_cap}) must be >= base ({effective_base})")
    return effective_base, effective_cap


def _evaluate_poll_response(
    response: Any,
    *,
    is_done: Callable[[Any], bool] | None,
    done_set: frozenset[str],
    failed_set: frozenset[str],
) -> tuple[bool, str | None]:
    if is_done is not None:
        status_val = response.get("status") if isinstance(response, dict) else None
        return bool(is_done(response)), (str(status_val).lower() if status_val is not None else None)

    if not isinstance(response, dict):
        raise ValueError(f"Invalid polling response type: {type(response).__name__}")

    status = response.get("status")
    if status is None:
        raise ValueError("Polling response is missing 'status' field")

    status_lower = str(status).lower()
    return (status_lower in done_set or status_lower in failed_set), status_lower


def _next_delay(
    current_delay: float,
    base: float,
    cap: float,
    jitter: bool,
    *,
    fixed_interval: bool = False,
) -> float:
    if fixed_interval:
        return min(cap, base)
    if not jitter:
        return min(cap, current_delay * 2)
    return min(cap, random.uniform(base, current_delay * 3))


def _timeout_payload(attempts: int, last_status: str | None, last_error: str | None) -> PollTimeoutResult:
    return {
        "status": "timeout",
        "ok": False,
        "attempts": attempts,
        "last_status": last_status or "unknown",
        "error": last_error,
    }


def _compute_file_md5_and_size(filepath: Path, chunk_size: int = DEFAULT_CHUNK_SIZE) -> tuple[str, int]:
    """Compute hex MD5 digest and byte size using `hashlib.file_digest`."""
    _ = chunk_size
    with filepath.open("rb") as handle:
        checksum_md5 = hashlib.file_digest(handle, "md5").hexdigest()
    return checksum_md5, filepath.stat().st_size


def _iter_file_chunks(filepath: Path, chunk_size: int) -> Iterator[bytes]:
    with filepath.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            yield chunk


async def _aiter_file_chunks(filepath: Path, chunk_size: int) -> AsyncIterator[bytes]:
    """Asynchronously stream local file chunks without blocking the event loop."""
    handle = await asyncio.to_thread(filepath.open, "rb")
    try:
        while chunk := await asyncio.to_thread(handle.read, chunk_size):
            yield chunk
    finally:
        await asyncio.to_thread(handle.close)


def download_file(
    url: str,
    output_path: str | Path,
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    timeout: float = DEFAULT_TIMEOUT,
    verify_ssl: bool | str | ssl.SSLContext = True,
    transport: httpx.BaseTransport | None = None,
) -> DownloadResult:
    """Stream a file atomically from a pre-signed URL to local disk without Sophos auth headers."""
    _validate_positive(chunk_size, "chunk_size")
    _validate_positive(timeout, "timeout")

    output_file = Path(output_path)
    effective_transport = (
        transport if transport is not None else httpx.HTTPTransport(verify=_resolve_ssl_verify(verify_ssl))
    )

    file_size = 0
    with (
        httpx.Client(timeout=timeout, follow_redirects=True, transport=effective_transport) as http,
        http.stream("GET", url) as response,
    ):
        response.raise_for_status()
        output_file.parent.mkdir(parents=True, exist_ok=True)
        tmp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=output_file.parent,
                prefix=f".{output_file.name}.",
                suffix=".part",
                delete=False,
            ) as handle:
                tmp_path = Path(handle.name)
                for chunk in response.iter_bytes(chunk_size=chunk_size):
                    if chunk:
                        handle.write(chunk)
                        file_size += len(chunk)
            os.replace(tmp_path, output_file)
            tmp_path = None
        finally:
            if tmp_path is not None:
                with contextlib.suppress(OSError):
                    tmp_path.unlink(missing_ok=True)

    return {
        "download_path": str(output_file.resolve()),
        "file_size": file_size,
        "status": "success",
    }


async def async_download_file(
    url: str,
    output_path: str | Path,
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    timeout: float = DEFAULT_TIMEOUT,
    verify_ssl: bool | str | ssl.SSLContext = True,
    transport: httpx.AsyncBaseTransport | None = None,
) -> DownloadResult:
    """Asynchronously stream a file atomically from a pre-signed URL to local disk."""
    _validate_positive(chunk_size, "chunk_size")
    _validate_positive(timeout, "timeout")

    output_file = Path(output_path)
    effective_transport = (
        transport if transport is not None else httpx.AsyncHTTPTransport(verify=_resolve_ssl_verify(verify_ssl))
    )

    file_size = 0
    async with (
        httpx.AsyncClient(timeout=timeout, follow_redirects=True, transport=effective_transport) as http,
        http.stream("GET", url) as response,
    ):
        response.raise_for_status()
        await asyncio.to_thread(output_file.parent.mkdir, parents=True, exist_ok=True)
        tmp_path: Path | None = None
        handle = None
        try:
            handle = await asyncio.to_thread(
                tempfile.NamedTemporaryFile,
                mode="wb",
                dir=output_file.parent,
                prefix=f".{output_file.name}.",
                suffix=".part",
                delete=False,
            )
            tmp_path = Path(handle.name)
            async for chunk in response.aiter_bytes(chunk_size=chunk_size):
                if chunk:
                    await asyncio.to_thread(handle.write, chunk)
                    file_size += len(chunk)
            await asyncio.to_thread(handle.close)
            handle = None
            await asyncio.to_thread(os.replace, tmp_path, output_file)
            tmp_path = None
        finally:
            if handle is not None:
                await asyncio.to_thread(handle.close)
            if tmp_path is not None:
                with contextlib.suppress(OSError):
                    await asyncio.to_thread(tmp_path.unlink, missing_ok=True)

    return {
        "download_path": str(output_file.resolve()),
        "file_size": file_size,
        "status": "success",
    }


def upload_file(
    url: str,
    file_path: str | Path,
    *,
    method: str = "PUT",
    headers: Mapping[str, str] | None = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    timeout: float = DEFAULT_TIMEOUT,
    verify_ssl: bool | str | ssl.SSLContext = True,
    transport: httpx.BaseTransport | None = None,
) -> UploadResult:
    """Stream a local file to a pre-signed URL and return its MD5 checksum and size."""
    _validate_positive(chunk_size, "chunk_size")
    _validate_positive(timeout, "timeout")

    filepath = Path(file_path)
    if not filepath.is_file():
        raise FileNotFoundError(f"File not found: {filepath}")

    checksum_md5, file_size = _compute_file_md5_and_size(filepath, chunk_size)
    request_headers = {"Content-Length": str(file_size), **(dict(headers) if headers else {})}
    effective_transport = (
        transport if transport is not None else httpx.HTTPTransport(verify=_resolve_ssl_verify(verify_ssl))
    )

    with httpx.Client(timeout=timeout, transport=effective_transport) as http:
        response = http.request(
            method,
            url,
            content=_iter_file_chunks(filepath, chunk_size),
            headers=request_headers,
        )
        response.raise_for_status()

    return {
        "http_status_code": response.status_code,
        "file_size": file_size,
        "checksum_md5": checksum_md5,
        "file_name": filepath.name,
        "upload_status": "success",
    }


async def async_upload_file(
    url: str,
    file_path: str | Path,
    *,
    method: str = "PUT",
    headers: Mapping[str, str] | None = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    timeout: float = DEFAULT_TIMEOUT,
    verify_ssl: bool | str | ssl.SSLContext = True,
    transport: httpx.AsyncBaseTransport | None = None,
) -> UploadResult:
    """Asynchronously stream a local file to a pre-signed URL and return MD5 and size."""
    _validate_positive(chunk_size, "chunk_size")
    _validate_positive(timeout, "timeout")

    filepath = Path(file_path)
    if not await asyncio.to_thread(filepath.is_file):
        raise FileNotFoundError(f"File not found: {filepath}")

    checksum_md5, file_size = await asyncio.to_thread(_compute_file_md5_and_size, filepath, chunk_size)
    request_headers = {"Content-Length": str(file_size), **(dict(headers) if headers else {})}
    effective_transport = (
        transport if transport is not None else httpx.AsyncHTTPTransport(verify=_resolve_ssl_verify(verify_ssl))
    )

    async with httpx.AsyncClient(timeout=timeout, transport=effective_transport) as http:
        response = await http.request(
            method,
            url,
            content=_aiter_file_chunks(filepath, chunk_size),
            headers=request_headers,
        )
        response.raise_for_status()

    return {
        "http_status_code": response.status_code,
        "file_size": file_size,
        "checksum_md5": checksum_md5,
        "file_name": filepath.name,
        "upload_status": "success",
    }


@overload
def poll_until[T](
    fetch_fn: Callable[[], T],
    *,
    is_done: Callable[[T], bool] | None = None,
    done_statuses: Collection[str] = DEFAULT_DONE_STATUSES,
    failed_statuses: Collection[str] = DEFAULT_FAILED_STATUSES,
    timeout: float = DEFAULT_TIMEOUT,
    max_attempts: int | None = None,
    base: float = 1.2,
    cap: float = 30.0,
    jitter: bool = True,
    interval: float | None = None,
    retry_api_errors: bool = True,
    raise_on_timeout: Literal[True] = True,
) -> T: ...


@overload
def poll_until[T](
    fetch_fn: Callable[[], T],
    *,
    is_done: Callable[[T], bool] | None = None,
    done_statuses: Collection[str] = DEFAULT_DONE_STATUSES,
    failed_statuses: Collection[str] = DEFAULT_FAILED_STATUSES,
    timeout: float = DEFAULT_TIMEOUT,
    max_attempts: int | None = None,
    base: float = 1.2,
    cap: float = 30.0,
    jitter: bool = True,
    interval: float | None = None,
    retry_api_errors: bool = True,
    raise_on_timeout: Literal[False],
) -> T | PollTimeoutResult: ...


@overload
def poll_until[T](
    fetch_fn: Callable[[], T],
    *,
    is_done: Callable[[T], bool] | None = None,
    done_statuses: Collection[str] = DEFAULT_DONE_STATUSES,
    failed_statuses: Collection[str] = DEFAULT_FAILED_STATUSES,
    timeout: float = DEFAULT_TIMEOUT,
    max_attempts: int | None = None,
    base: float = 1.2,
    cap: float = 30.0,
    jitter: bool = True,
    interval: float | None = None,
    retry_api_errors: bool = True,
    raise_on_timeout: bool,
) -> T | PollTimeoutResult: ...


def poll_until[T](
    fetch_fn: Callable[[], T],
    *,
    is_done: Callable[[T], bool] | None = None,
    done_statuses: Collection[str] = DEFAULT_DONE_STATUSES,
    failed_statuses: Collection[str] = DEFAULT_FAILED_STATUSES,
    timeout: float = DEFAULT_TIMEOUT,
    max_attempts: int | None = None,
    base: float = 1.2,
    cap: float = 30.0,
    jitter: bool = True,
    interval: float | None = None,
    retry_api_errors: bool = True,
    raise_on_timeout: bool = True,
) -> T | PollTimeoutResult:
    """Poll `fetch_fn()` with exponential backoff and jitter until completion."""
    effective_base, effective_cap = _resolve_polling_params(
        timeout=timeout,
        max_attempts=max_attempts,
        base=base,
        cap=cap,
        interval=interval,
    )
    done_set = frozenset(s.lower() for s in done_statuses)
    failed_set = frozenset(s.lower() for s in failed_statuses)

    deadline = time.monotonic() + timeout
    attempt = 0
    delay = effective_base
    last_status: str | None = None
    last_error: str | None = None

    while True:
        attempt += 1
        try:
            response = fetch_fn()
            finished, status_lower = _evaluate_poll_response(
                response,
                is_done=is_done,
                done_set=done_set,
                failed_set=failed_set,
            )
            if status_lower is not None:
                last_status = status_lower
            if finished:
                return response
        except (AuthenticationError, AuthorizationError):
            raise
        except FusionApiError as exc:
            if not retry_api_errors:
                raise
            last_error = str(exc)

        remaining = deadline - time.monotonic()
        if remaining <= 0 or (max_attempts is not None and attempt >= max_attempts):
            if raise_on_timeout:
                raise TimeoutError(
                    f"Polling timed out after {attempt} attempt(s); last_status={last_status!r}, last_error={last_error!r}"
                )
            return _timeout_payload(attempt, last_status, last_error)

        delay = _next_delay(delay, effective_base, effective_cap, jitter, fixed_interval=interval is not None)
        time.sleep(min(delay, remaining))


@overload
async def async_poll_until[T](
    fetch_fn: Callable[[], Awaitable[T]],
    *,
    is_done: Callable[[T], bool] | None = None,
    done_statuses: Collection[str] = DEFAULT_DONE_STATUSES,
    failed_statuses: Collection[str] = DEFAULT_FAILED_STATUSES,
    timeout: float = DEFAULT_TIMEOUT,
    max_attempts: int | None = None,
    base: float = 1.2,
    cap: float = 30.0,
    jitter: bool = True,
    interval: float | None = None,
    retry_api_errors: bool = True,
    raise_on_timeout: Literal[True] = True,
) -> T: ...


@overload
async def async_poll_until[T](
    fetch_fn: Callable[[], Awaitable[T]],
    *,
    is_done: Callable[[T], bool] | None = None,
    done_statuses: Collection[str] = DEFAULT_DONE_STATUSES,
    failed_statuses: Collection[str] = DEFAULT_FAILED_STATUSES,
    timeout: float = DEFAULT_TIMEOUT,
    max_attempts: int | None = None,
    base: float = 1.2,
    cap: float = 30.0,
    jitter: bool = True,
    interval: float | None = None,
    retry_api_errors: bool = True,
    raise_on_timeout: Literal[False],
) -> T | PollTimeoutResult: ...


@overload
async def async_poll_until[T](
    fetch_fn: Callable[[], Awaitable[T]],
    *,
    is_done: Callable[[T], bool] | None = None,
    done_statuses: Collection[str] = DEFAULT_DONE_STATUSES,
    failed_statuses: Collection[str] = DEFAULT_FAILED_STATUSES,
    timeout: float = DEFAULT_TIMEOUT,
    max_attempts: int | None = None,
    base: float = 1.2,
    cap: float = 30.0,
    jitter: bool = True,
    interval: float | None = None,
    retry_api_errors: bool = True,
    raise_on_timeout: bool,
) -> T | PollTimeoutResult: ...


async def async_poll_until[T](
    fetch_fn: Callable[[], Awaitable[T]],
    *,
    is_done: Callable[[T], bool] | None = None,
    done_statuses: Collection[str] = DEFAULT_DONE_STATUSES,
    failed_statuses: Collection[str] = DEFAULT_FAILED_STATUSES,
    timeout: float = DEFAULT_TIMEOUT,
    max_attempts: int | None = None,
    base: float = 1.2,
    cap: float = 30.0,
    jitter: bool = True,
    interval: float | None = None,
    retry_api_errors: bool = True,
    raise_on_timeout: bool = True,
) -> T | PollTimeoutResult:
    """Asynchronously poll `await fetch_fn()` with exponential backoff and a hard wall-clock timeout."""
    effective_base, effective_cap = _resolve_polling_params(
        timeout=timeout,
        max_attempts=max_attempts,
        base=base,
        cap=cap,
        interval=interval,
    )
    done_set = frozenset(s.lower() for s in done_statuses)
    failed_set = frozenset(s.lower() for s in failed_statuses)

    attempt = 0
    delay = effective_base
    last_status: str | None = None
    last_error: str | None = None

    try:
        async with asyncio.timeout(timeout):
            while True:
                attempt += 1
                try:
                    response = await fetch_fn()
                    finished, status_lower = _evaluate_poll_response(
                        response,
                        is_done=is_done,
                        done_set=done_set,
                        failed_set=failed_set,
                    )
                    if status_lower is not None:
                        last_status = status_lower
                    if finished:
                        return response
                except (AuthenticationError, AuthorizationError):
                    raise
                except FusionApiError as exc:
                    if not retry_api_errors:
                        raise
                    last_error = str(exc)

                if max_attempts is not None and attempt >= max_attempts:
                    if raise_on_timeout:
                        raise TimeoutError(
                            f"Polling timed out after {attempt} attempt(s); last_status={last_status!r}, last_error={last_error!r}"
                        )
                    return _timeout_payload(attempt, last_status, last_error)

                delay = _next_delay(delay, effective_base, effective_cap, jitter, fixed_interval=interval is not None)
                await asyncio.sleep(delay)
    except TimeoutError:
        if raise_on_timeout:
            raise TimeoutError(
                f"Polling timed out after {attempt} attempt(s); last_status={last_status!r}, last_error={last_error!r}"
            ) from None
        return _timeout_payload(attempt, last_status, last_error)


def poll_transaction(
    client: FusionClient,
    endpoint: str,
    *,
    id: str | Mapping[str, str] | Sequence[str] | None = None,
    params: Mapping[str, Any] | None = None,
    **poll_kwargs: Unpack[PollOptions],
) -> Any:
    """Poll a Sophos Fusion transaction/run status endpoint using `FusionClient`."""
    return poll_until(
        lambda: client.get(endpoint, id=id, params=params),
        **poll_kwargs,
    )


async def async_poll_transaction(
    client: AsyncFusionClient,
    endpoint: str,
    *,
    id: str | Mapping[str, str] | Sequence[str] | None = None,
    params: Mapping[str, Any] | None = None,
    **poll_kwargs: Unpack[PollOptions],
) -> Any:
    """Asynchronously poll a Sophos Fusion transaction/run status endpoint."""
    return await async_poll_until(
        lambda: client.get(endpoint, id=id, params=params),
        **poll_kwargs,
    )


__all__ = [
    "DEFAULT_CHUNK_SIZE",
    "DEFAULT_DONE_STATUSES",
    "DEFAULT_FAILED_STATUSES",
    "DEFAULT_TIMEOUT",
    "S3_TAR_UPLOAD_HEADERS",
    "DownloadResult",
    "PollOptions",
    "PollTimeoutResult",
    "UploadResult",
    "async_download_file",
    "async_poll_transaction",
    "async_poll_until",
    "async_upload_file",
    "download_file",
    "poll_transaction",
    "poll_until",
    "upload_file",
]
