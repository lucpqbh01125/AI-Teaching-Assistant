"""JWT authentication middleware (optional fallback; routes use Depends(get_current_user))."""

import logging
from typing import Tuple

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from core.constants import ERR_NOT_AUTHENTICATED
from database.session import SessionLocal
from dependencies.deps import resolve_user_from_token

logger = logging.getLogger(__name__)

IGNORE_PATHS: Tuple[str, ...] = (
    "/api/docs",
    "/docs",
    "/openapi.json",
    "/api/openapi.json",
    "/redoc",
    "/static",
)


class JWTAuthMiddleware(BaseHTTPMiddleware):
    """Validates Bearer JWT tokens for protected sub-apps without blocking disk I/O."""

    async def dispatch(self, request: Request, call_next):
        if request.method == "OPTIONS" or any(
            request.url.path.startswith(path) for path in IGNORE_PATHS
        ):
            return await call_next(request)

        authorization = request.headers.get("Authorization")
        if not authorization or not authorization.startswith("Bearer "):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": ERR_NOT_AUTHENTICATED},
                headers={"WWW-Authenticate": "Bearer"},
            )

        parts = authorization.split(" ", 1)
        token = parts[1].strip() if len(parts) == 2 else ""
        if not token:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": ERR_NOT_AUTHENTICATED},
                headers={"WWW-Authenticate": "Bearer"},
            )

        db = SessionLocal()
        try:
            user = resolve_user_from_token(db, token)
        finally:
            db.close()

        if user is None:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": ERR_NOT_AUTHENTICATED},
                headers={"WWW-Authenticate": "Bearer"},
            )

        request.state.user = user
        return await call_next(request)
