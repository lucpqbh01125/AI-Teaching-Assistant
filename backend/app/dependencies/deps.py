"""Reusable FastAPI dependencies: DB sessions, authentication, and pagination."""

import logging
from dataclasses import dataclass
from typing import Generator, Optional

from fastapi import Depends, Header, Query
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from core.config import settings
from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, ERR_NOT_AUTHENTICATED, MAX_LIMIT
from core.exceptions import ForbiddenError, UnauthorizedError
from core.security import decode_access_token
from database.session import SessionLocal
from models.user import User
from repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)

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


def resolve_user_from_token(db: Session, token: str) -> Optional[User]:
    """Decode a JWT access token and return the corresponding User, or None if invalid."""
    payload = decode_access_token(token)
    if payload is None or "sub" not in payload:
        return None
    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError):
        return None
    return UserRepository(db).get_by_id(user_id)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Retrieve the authenticated user from the Bearer JWT token."""
    user = resolve_user_from_token(db, token)
    if user is None:
        raise UnauthorizedError(ERR_NOT_AUTHENTICATED)
    return user


def verify_internal_or_authenticated(
    x_internal_api_key: Optional[str] = Header(default=None, alias="X-Internal-API-Key"),
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """
    Protect internal/bot endpoints:
    - Accepts valid X-Internal-API-Key when INTERNAL_API_KEY is configured.
    - Otherwise requires a valid Bearer JWT user token.
    """
    if settings.INTERNAL_API_KEY and x_internal_api_key == settings.INTERNAL_API_KEY:
        return None

    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ", 1)[1].strip()
        user = resolve_user_from_token(db, token)
        if user is not None:
            return user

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
