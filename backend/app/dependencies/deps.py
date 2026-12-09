"""Reusable FastAPI dependencies: DB sessions, authentication, constant-time internal key, pagination."""

import hmac
from dataclasses import dataclass
from typing import Generator, Optional

from fastapi import Depends, Header, Query
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from core.config import settings
from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, ERR_NOT_AUTHENTICATED, MAX_LIMIT
from core.exceptions import ForbiddenError, UnauthorizedError
from core.security import decode_access_token, verify_token_version
from database.session import SessionLocal
from models.user import User
from repositories.user_repository import UserRepository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_db() -> Generator[Session, None, None]:
    """Provide a transactional SQLAlchemy session with automatic rollback on error."""
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def _is_valid_internal_key(provided: Optional[str]) -> bool:
    if not settings.INTERNAL_API_KEY or not provided:
        return False
    return hmac.compare_digest(provided, settings.INTERNAL_API_KEY)


def resolve_user_from_token(db: Session, token: str) -> Optional[User]:
    """Decode a JWT access token and return the corresponding User, or None if invalid/revoked."""
    payload = decode_access_token(token)
    if payload is None or "sub" not in payload:
        return None
    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError):
        return None
    user = UserRepository(db).get_by_id(user_id)
    if user is None or not verify_token_version(payload, user):
        return None
    return user


@dataclass(frozen=True)
class AuthenticatedUserSnapshot:
    """Lightweight immutable user identity detached from any SQLAlchemy session."""

    id: int
    name: str
    email: str
    is_admin: bool = False


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Retrieve the authenticated user from the Bearer JWT token."""
    user = resolve_user_from_token(db, token)
    if user is None:
        raise UnauthorizedError(ERR_NOT_AUTHENTICATED)
    return user


def get_current_user_detached(
    token: str = Depends(oauth2_scheme),
) -> AuthenticatedUserSnapshot:
    """
    Authenticate the caller using a short-lived DB session that closes immediately.
    Use on async endpoints making long external I/O calls (e.g. LLM HTTP) so DB pool
    connections are never held idle across network awaits.
    """
    db = SessionLocal()
    try:
        user = resolve_user_from_token(db, token)
        if user is None:
            raise UnauthorizedError(ERR_NOT_AUTHENTICATED)
        return AuthenticatedUserSnapshot(
            id=user.id,
            name=user.name,
            email=user.email,
            is_admin=bool(getattr(user, "is_admin", False)),
        )
    finally:
        db.close()


def require_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """Require an authenticated admin user."""
    if not getattr(current_user, "is_admin", False):
        raise ForbiddenError("Administrator privileges are required")
    return current_user


def require_internal_api_key(
    x_internal_api_key: Optional[str] = Header(default=None, alias="X-Internal-API-Key"),
) -> bool:
    """Protect strictly internal operational endpoints with constant-time key verification."""
    if not _is_valid_internal_key(x_internal_api_key):
        raise ForbiddenError("Valid X-Internal-API-Key is required")
    return True


def verify_internal_or_authenticated(
    x_internal_api_key: Optional[str] = Header(default=None, alias="X-Internal-API-Key"),
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """
    Protect internal/bot endpoints:
    - Returns None when called with a valid X-Internal-API-Key (full internal scope).
    - Returns the authenticated User when called with a valid Bearer JWT (self-only scope).
    """
    if _is_valid_internal_key(x_internal_api_key):
        return None

    if authorization:
        scheme, _, raw_token = authorization.partition(" ")
        token = raw_token.strip()
        if scheme.lower() == "bearer" and token:
            user = resolve_user_from_token(db, token)
            if user is not None:
                return user
        raise UnauthorizedError(ERR_NOT_AUTHENTICATED)

    raise ForbiddenError("Valid internal API key or authentication token is required")


@dataclass(frozen=True)
class PaginationParams:
    skip: int = DEFAULT_SKIP
    limit: int = DEFAULT_LIMIT


def get_pagination(
    skip: int = Query(DEFAULT_SKIP, ge=0, description="Number of items to skip"),
    limit: int = Query(
        DEFAULT_LIMIT, ge=1, le=MAX_LIMIT, description="Maximum items to return"
    ),
) -> PaginationParams:
    """Reusable pagination query parameters dependency."""
    return PaginationParams(skip=skip, limit=limit)
