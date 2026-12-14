"""Reusable FastAPI rate-limiting dependencies with reverse-proxy IP extraction."""

from typing import Callable

from fastapi import Request

from core.config import settings
from core.exceptions import RateLimitError
from core.security import check_rate_limit


def resolve_client_ip(request: Request) -> str:
    """Extract client IP safely, trusting X-Forwarded-For only from configured trusted proxies."""
    direct_host = request.client.host if request.client else "unknown"
    trusted_proxies = set(getattr(settings, "TRUSTED_PROXIES", []) or [])
    if trusted_proxies and direct_host in trusted_proxies:
        forwarded = request.headers.get("X-Forwarded-For", "").strip()
        if forwarded:
            hops = [hop.strip() for hop in forwarded.split(",") if hop.strip()]
            for hop in reversed(hops):
                if hop not in trusted_proxies:
                    return hop[:64]
            if hops:
                return hops[0][:64]
    return direct_host[:64]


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
