"""HTTP observability middleware: X-Request-ID correlation and structured request access logging."""

import logging
import re
import time
import uuid
from contextvars import ContextVar

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("app.access")

_request_id_ctx: ContextVar[str] = ContextVar("request_id", default="")

_SAFE_REQUEST_ID_MAX_LEN = 64
_SAFE_REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def get_request_id() -> str:
    """Return the correlation ID bound to the current request context."""
    return _request_id_ctx.get()


def _resolve_request_id(raw: str | None) -> str:
    if raw:
        cleaned = raw.strip()
        if (
            cleaned
            and len(cleaned) <= _SAFE_REQUEST_ID_MAX_LEN
            and _SAFE_REQUEST_ID_PATTERN.fullmatch(cleaned)
        ):
            return cleaned
    return uuid.uuid4().hex


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Attach a correlation ID (X-Request-ID) to every request/response and log structured access metrics."""

    async def dispatch(self, request: Request, call_next) -> Response:
        req_id = _resolve_request_id(request.headers.get("X-Request-ID"))
        token = _request_id_ctx.set(req_id)
        request.state.request_id = req_id
        started = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            duration_ms = round((time.perf_counter() - started) * 1000, 2)
            logger.error(
                "request_error request_id=%s method=%s path=%s duration_ms=%.2f",
                req_id,
                request.method,
                request.url.path,
                duration_ms,
            )
            _request_id_ctx.reset(token)
            raise

        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        response.headers["X-Request-ID"] = req_id
        if request.url.path not in {"/health/live", "/health/ready"}:
            logger.info(
                "request_complete request_id=%s method=%s path=%s status=%d duration_ms=%.2f",
                req_id,
                request.method,
                request.url.path,
                response.status_code,
                duration_ms,
            )
        _request_id_ctx.reset(token)
        return response
