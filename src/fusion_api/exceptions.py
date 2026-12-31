"""Exceptions for the Sophos Fusion CRUD SDK."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any


class FusionApiError(Exception):
    """Base exception for all Sophos Fusion API errors."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        error: str | None = None,
        code: str | int | None = None,
        response_body: Any = None,
        request_url: str | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error = error
        self.code = code
        self.response_body = response_body
        self.request_url = request_url

    def __str__(self) -> str:
        parts = [self.message]
        if self.status_code is not None:
            parts.append(f"(Status: {self.status_code})")
        if self.error:
            parts.append(f"Error: {self.error}")
        if self.code is not None:
            parts.append(f"Code: {self.code}")
        return " ".join(parts)


class AuthenticationError(FusionApiError):
    """Raised on 401 Unauthorized or OAuth2 token failure."""


class AuthorizationError(FusionApiError):
    """Raised on 403 Forbidden."""


class NotFoundError(FusionApiError):
    """Raised on 404 Not Found."""


class BadRequestError(FusionApiError):
    """Raised on 400 Bad Request."""


class ConflictError(FusionApiError):
    """Raised on 409 Conflict."""


class UnprocessableEntityError(FusionApiError):
    """Raised on 422 Unprocessable Entity."""


class RateLimitError(FusionApiError):
    """Raised on 429 Too Many Requests."""

    def __init__(
        self,
        message: str,
        retry_after: float | None = None,
        status_code: int | None = 429,
        error: str | None = None,
        code: str | int | None = None,
        response_body: Any = None,
        request_url: str | None = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            error=error,
            code=code,
            response_body=response_body,
            request_url=request_url,
        )
        self.retry_after = retry_after


class InternalServerError(FusionApiError):
    """Raised on 500 Internal Server Error."""


class BadGatewayError(FusionApiError):
    """Raised on 502 Bad Gateway."""


class ServiceUnavailableError(FusionApiError):
    """Raised on 503 Service Unavailable."""


class GatewayTimeoutError(FusionApiError):
    """Raised on 504 Gateway Timeout."""


class FusionConnectionError(FusionApiError):
    """Raised on underlying network or transport failures."""


class FusionTimeoutError(FusionApiError):
    """Raised when a request exceeds configured timeout limits."""


class TenantNotSelectedError(FusionApiError):
    """Raised when a tenant-scoped endpoint is called without selecting a tenant."""


class GraphQLError(FusionApiError):
    """Raised when a GraphQL HTTP 200 response contains a non-empty 'errors' list."""

    def __init__(
        self,
        message: str,
        *,
        errors: Sequence[Any] = (),
        data: Any = None,
        status_code: int | None = 200,
        response_body: Any = None,
        request_url: str | None = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            error="graphqlError",
            response_body=response_body,
            request_url=request_url,
        )
        self.errors = list(errors)
        self.data = data


__all__ = [
    "AuthenticationError",
    "AuthorizationError",
    "BadGatewayError",
    "BadRequestError",
    "ConflictError",
    "FusionApiError",
    "FusionConnectionError",
    "FusionTimeoutError",
    "GatewayTimeoutError",
    "GraphQLError",
    "InternalServerError",
    "NotFoundError",
    "RateLimitError",
    "ServiceUnavailableError",
    "TenantNotSelectedError",
    "UnprocessableEntityError",
]
