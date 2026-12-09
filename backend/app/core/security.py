"""Password hashing, JWT access/refresh token helpers, token revocation, and rate limiting."""

import time
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from cache.redis_client import get_cache, incr_with_ttl, set_cache
from core.config import settings
from core.constants import PASSWORD_HASH_SCHEME

pwd_context = CryptContext(schemes=[PASSWORD_HASH_SCHEME], deprecated="auto")

_REVOKED_TOKEN_PREFIX = "revoked_jti:"
_RATE_LIMIT_PREFIX = "rate_limit:"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    return pwd_context.hash(password)


def create_access_token(
    data: Dict[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    """Create a signed JWT access token with `jti`, `type`, `iat`, and `exp` claims."""
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update(
        {
            "jti": uuid.uuid4().hex,
            "type": "access",
            "iat": now,
            "exp": expire,
        }
    )
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(
    data: Dict[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    """Create a signed JWT refresh token."""
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    to_encode.update(
        {
            "jti": uuid.uuid4().hex,
            "type": "refresh",
            "iat": now,
            "exp": expire,
        }
    )
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str, expected_type: Optional[str] = "access") -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT token, checking token type and revocation denylist."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None

    token_type = payload.get("type", "access")
    if expected_type is not None and token_type != expected_type:
        return None

    jti = payload.get("jti")
    if jti and is_token_revoked(jti):
        return None

    return payload


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT access token; returns None on invalid/expired/revoked token."""
    return decode_token(token, expected_type="access")


def revoke_token_payload(payload: Dict[str, Any]) -> None:
    """Record a token's `jti` in the cache denylist until its expiration time."""
    jti = payload.get("jti")
    exp = payload.get("exp")
    if not jti:
        return
    ttl = max(int(exp - time.time()), 60) if isinstance(exp, (int, float)) else 3600
    set_cache(f"{_REVOKED_TOKEN_PREFIX}{jti}", True, ttl=ttl)


def is_token_revoked(jti: str) -> bool:
    """Check whether a JWT ID has been explicitly revoked."""
    return bool(get_cache(f"{_REVOKED_TOKEN_PREFIX}{jti}"))


def check_rate_limit(scope: str, identifier: str, max_requests: int, window_seconds: int) -> bool:
    """Return True if the request is allowed within the rate limit window, False if exceeded."""
    key = f"{_RATE_LIMIT_PREFIX}{scope}:{identifier}"
    count = incr_with_ttl(key, ttl=window_seconds)
    return count <= max_requests
