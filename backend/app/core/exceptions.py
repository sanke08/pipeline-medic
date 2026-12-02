"""
Centralized application exceptions and FastAPI exception handlers.

What:
    Defines domain-agnostic base exceptions and maps them to consistent
    JSON HTTP error responses.

Why:
    Prevents unhandled stack traces or inconsistent error payloads from
    leaking internal details (such as database credentials) to API clients,
    while keeping error handling uniform across all endpoints.

How:
    Custom exceptions inherit from PipelineMedicError and carry an HTTP
    status code, machine-readable error_code, human-readable message, and
    optional safe details dictionary.
"""

from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.logging.logger import get_logger

logger = get_logger(__name__)


class ErrorResponse(BaseModel):
    """Standard JSON structure returned by all API error responses."""

    error_code: str
    message: str
    details: dict[str, Any] | None = None


class PipelineMedicError(Exception):
    """Base exception for all expected application errors."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "internal_error"

    def __init__(
        self,
        message: str,
        *,
        error_code: str | None = None,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if error_code is not None:
            self.error_code = error_code
        if status_code is not None:
            self.status_code = status_code
        self.details = details


class NotFoundError(PipelineMedicError):
    """Raised when a requested resource does not exist or is not visible."""

    status_code = status.HTTP_404_NOT_FOUND
    error_code = "not_found"


class ConflictError(PipelineMedicError):
    """Raised when an operation conflicts with current state or uniqueness rules."""

    status_code = status.HTTP_409_CONFLICT
    error_code = "conflict"


class AuthorizationError(PipelineMedicError):
    """Raised when an actor lacks permission for an operation."""

    status_code = status.HTTP_403_FORBIDDEN
    error_code = "forbidden"


class AuthenticationError(PipelineMedicError):
    """Raised when authentication credentials or tokens are missing or invalid."""

    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "unauthorized"


class DomainValidationError(PipelineMedicError):
    """Raised when input or state fails business validation rules."""

    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    error_code = "validation_error"


class DatabaseError(PipelineMedicError):
    """Raised when a database operation fails unexpectedly."""

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_code = "database_unavailable"


def register_exception_handlers(app: FastAPI) -> None:
    """
    Attach centralized exception handlers to the FastAPI application.

    Args:
        app: FastAPI application instance.
    """

    @app.exception_handler(PipelineMedicError)
    async def handle_application_error(
        request: Request,
        exc: PipelineMedicError,
    ) -> JSONResponse:
        logger.warning(
            "Application error on %s %s: [%s] %s",
            request.method,
            request.url.path,
            exc.error_code,
            exc.message,
        )
        body = ErrorResponse(
            error_code=exc.error_code,
            message=exc.message,
            details=exc.details,
        )
        return JSONResponse(status_code=exc.status_code, content=body.model_dump())

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        logger.info(
            "Request validation failed on %s %s",
            request.method,
            request.url.path,
        )
        body = ErrorResponse(
            error_code="request_validation_error",
            message="Request validation failed.",
            details={"errors": exc.errors()},
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=body.model_dump(),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception(
            "Unhandled exception on %s %s",
            request.method,
            request.url.path,
        )
        body = ErrorResponse(
            error_code="internal_server_error",
            message="An unexpected internal error occurred.",
            details=None,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=body.model_dump(),
        )
