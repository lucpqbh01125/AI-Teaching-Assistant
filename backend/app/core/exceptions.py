"""Domain exceptions and centralized FastAPI exception handlers."""

import logging
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from core.constants import ERR_FORBIDDEN, ERR_INTERNAL_SERVER, ERR_RATE_LIMIT
from core.middleware import get_request_id

logger = logging.getLogger(__name__)


def _error_body(detail: Any, code: str) -> Dict[str, Any]:
    body: Dict[str, Any] = {"detail": detail, "code": code}
    req_id = get_request_id()
    if req_id:
        body["request_id"] = req_id
    return body


class AppException(Exception):
    """Base domain exception decoupled from FastAPI HTTP layer."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail: str = ERR_INTERNAL_SERVER

    def __init__(
        self,
        detail: Optional[str] = None,
        *,
        status_code: Optional[int] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> None:
        self.detail = detail or self.default_detail
        if status_code is not None:
            self.status_code = status_code
        self.headers = headers
        super().__init__(self.detail)


class BadRequestError(AppException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Invalid request parameters"


class UnauthorizedError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Authentication required"

    def __init__(self, detail: Optional[str] = None) -> None:
        super().__init__(detail, headers={"WWW-Authenticate": "Bearer"})


class ForbiddenError(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = ERR_FORBIDDEN


class NotFoundError(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Resource not found"


class ConflictError(AppException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Resource already exists or conflicts with existing state"


class ExternalServiceError(AppException):
    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "External service unavailable"


class RateLimitError(AppException):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_detail = ERR_RATE_LIMIT


def ensure_owned_resource(
    resource: Any,
    user_id: int,
    resource_name: str = "Resource",
    owner_attr: str = "owner_id",
) -> Any:
    """Validate that a resource exists and belongs to the specified user."""
    if resource is None:
        raise NotFoundError(f"{resource_name} not found")
    if getattr(resource, owner_attr, None) != user_id:
        raise ForbiddenError(f"You do not have permission to access this {resource_name.lower()}")
    return resource


def register_exception_handlers(app: FastAPI) -> None:
    """Attach centralized exception handlers so internal details never leak to clients."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        if exc.status_code >= 500:
            logger.error(
                "AppException request_id=%s on %s %s: %s",
                get_request_id(),
                request.method,
                request.url.path,
                exc.detail,
            )
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(exc.detail, type(exc).__name__),
            headers=exc.headers,
        )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(exc.detail, f"HTTP_{exc.status_code}"),
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        # Strip raw "input" values so sensitive fields (passwords, tokens) are never echoed back.
        sanitized_errors = [
            {k: v for k, v in err.items() if k != "input"}
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=_error_body(jsonable_encoder(sanitized_errors), "VALIDATION_ERROR"),
        )

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
        logger.warning(
            "Database integrity error request_id=%s on %s %s: %s",
            get_request_id(),
            request.method,
            request.url.path,
            exc,
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=_error_body(
                "Operation violates a data uniqueness or integrity constraint",
                "INTEGRITY_CONFLICT",
            ),
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
        logger.exception(
            "Database error request_id=%s on %s %s",
            get_request_id(),
            request.method,
            request.url.path,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_error_body(ERR_INTERNAL_SERVER, "DATABASE_ERROR"),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "Unhandled error request_id=%s on %s %s",
            get_request_id(),
            request.method,
            request.url.path,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_error_body(ERR_INTERNAL_SERVER, "INTERNAL_ERROR"),
        )
