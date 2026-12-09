"""Password hashing, JWT access/refresh token helpers, token revocation, and rate limiting."""

import uuid
from datetime import timedelta
from typing import Any, Dict, Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from cache.redis_client import get_cache, incr_with_ttl, set_cache, set_if_absent
from core.config import settings
from core.constants import (
    CACHE_PREFIX_RATE_LIMIT,
    CACHE_PREFIX_REVOKED_JTI,
    PASSWORD_HASH_SCHEME,
    TOKEN_TYPE_ACCESS,
    TOKEN_TYPE_REFRESH,
)
from utils.datetime_utils import utc_now

pwd_context = CryptContext(schemes=[PASSWORD_HASH_SCHEME], deprecated="auto")

_JWT_DECODE_OPTIONS = {
    "verify_signature": True,
    "verify_exp": True,
    "verify_iat": True,
    "require_exp": True,
    "require_iat": True,
    "require_sub": True,
}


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
    now = utc_now()
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update(
        {
            "jti": uuid.uuid4().hex,
            "type": TOKEN_TYPE_ACCESS,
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
    now = utc_now()
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    to_encode.update(
        {
            "jti": uuid.uuid4().hex,
            "type": TOKEN_TYPE_REFRESH,
            "iat": now,
            "exp": expire,
        }
    )
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(
    token: str, expected_type: Optional[str] = TOKEN_TYPE_ACCESS
) -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT token, checking required claims, token type, and revocation denylist."""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options=_JWT_DECODE_OPTIONS,
        )
    except JWTError:
        return None

    token_type = payload.get("type")
    if expected_type is not None and token_type != expected_type:
        return None

    jti = payload.get("jti")
    if not isinstance(jti, str) or not jti.strip():
        return None

    if is_token_revoked(jti):
        return None

    return payload


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT access token; returns None on invalid/expired/revoked token."""
    return decode_token(token, expected_type=TOKEN_TYPE_ACCESS)


def _compute_revocation_ttl(payload: Dict[str, Any]) -> int:
    exp = payload.get("exp")
    if isinstance(exp, (int, float)):
        return max(int(exp - utc_now().timestamp()), 60)
    return 3600


def revoke_token_payload(payload: Dict[str, Any]) -> None:
    """Record a token's `jti` in the cache denylist until its expiration time."""
    jti = payload.get("jti")
    if not jti:
        return
    set_cache(f"{CACHE_PREFIX_REVOKED_JTI}{jti}", True, ttl=_compute_revocation_ttl(payload))


def revoke_token_payload_once(payload: Dict[str, Any]) -> bool:
    """
    Atomically revoke a token's `jti` (SET NX EX).
    Returns True if this caller performed the revocation, False if already revoked (replay/race).
    """
    jti = payload.get("jti")
    if not jti:
        return False
    return set_if_absent(
        f"{CACHE_PREFIX_REVOKED_JTI}{jti}", True, ttl=_compute_revocation_ttl(payload)
    )


def is_token_revoked(jti: str) -> bool:
    """Check whether a JWT ID has been explicitly revoked."""
    return bool(get_cache(f"{CACHE_PREFIX_REVOKED_JTI}{jti}"))


def verify_token_version(payload: Dict[str, Any], user: Any) -> bool:
    """Verify that the JWT `tv` claim strictly matches the user's current `token_version`."""
    token_version = payload.get("tv")
    if token_version is None or isinstance(token_version, bool):
        return False
    try:
        parsed_version = int(token_version)
    except (TypeError, ValueError):
        return False
    current_version = int(getattr(user, "token_version", 1) or 1)
    return parsed_version == current_version


def check_rate_limit(scope: str, identifier: str, max_requests: int, window_seconds: int) -> bool:
    """Return True if the request is allowed within the rate limit window, False if exceeded."""
    key = f"{CACHE_PREFIX_RATE_LIMIT}{scope}:{identifier}"
    count = incr_with_ttl(key, ttl=window_seconds)
    return count <= max_requests
