"""Reusable FastAPI rate-limiting dependencies with reverse-proxy IP extraction."""

from typing import Callable

from fastapi import Request

from core.config import settings
from core.exceptions import RateLimitError
from core.security import check_rate_limit


def resolve_client_ip(request: Request) -> str:
    """Extract client IP, preferring the leftmost X-Forwarded-For entry behind a reverse proxy."""
    forwarded = request.headers.get("X-Forwarded-For", "").strip()
    if forwarded:
        first_hop = forwarded.split(",")[0].strip()
        if first_hop:
            return first_hop[:64]
    return request.client.host if request.client else "unknown"


def enforce_auth_rate_limit(request: Request, scope: str) -> None:
    """Apply configured auth rate limit for the given scope and client IP."""
    if settings.ENVIRONMENT == "testing":
        return
    client_ip = resolve_client_ip(request)
    allowed = check_rate_limit(
        scope,
        client_ip,
        max_requests=settings.AUTH_RATE_LIMIT_MAX,
        window_seconds=settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
    )
    if not allowed:
        raise RateLimitError("Too many authentication attempts. Please try again later.")


def rate_limit(scope: str) -> Callable[[Request], None]:
    """Dependency factory enforcing per-IP auth rate limiting for an endpoint scope."""

    def _dependency(request: Request) -> None:
        enforce_auth_rate_limit(request, scope)

    return _dependency
