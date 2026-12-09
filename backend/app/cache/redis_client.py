"""Redis cache client with lazy initialization, periodic reconnect, and bounded in-memory fallback."""

import json
import logging
import threading
import time
from collections import OrderedDict
from typing import Any, Optional, Tuple

import redis

from core.config import settings
from core.constants import (
    CACHE_PREFIX_REVOKED_JTI,
    REDIS_FALLBACK_MAX_ENTRIES,
    REDIS_RECONNECT_INTERVAL_SECONDS,
    REDIS_SECURITY_FALLBACK_MAX_ENTRIES,
    REDIS_SOCKET_TIMEOUT_SECONDS,
)

logger = logging.getLogger(__name__)

DEFAULT_TTL = settings.REDIS_DEFAULT_TTL
_RECONNECT_INTERVAL_SECONDS = REDIS_RECONNECT_INTERVAL_SECONDS
_MAX_FALLBACK_ENTRIES = REDIS_FALLBACK_MAX_ENTRIES
_MAX_SECURITY_FALLBACK_ENTRIES = REDIS_SECURITY_FALLBACK_MAX_ENTRIES


class InMemoryFallbackCache:
    """Thread-safe, bounded, TTL-aware in-memory fallback cache used when Redis is unavailable."""

    def __init__(self, max_entries: int = _MAX_FALLBACK_ENTRIES) -> None:
        self._max_entries = max_entries
        self._lock = threading.Lock()
        self._cache: OrderedDict[str, Tuple[Any, Optional[float]]] = OrderedDict()

    def _is_expired(self, expires_at: Optional[float]) -> bool:
        return expires_at is not None and time.monotonic() >= expires_at

    def _evict_expired(self) -> None:
        now = time.monotonic()
        expired = [k for k, (_, exp) in self._cache.items() if exp is not None and now >= exp]
        for k in expired:
            self._cache.pop(k, None)

    def _evict_overflow(self, *, inserting_new_key: bool = True) -> None:
        if inserting_new_key:
            while len(self._cache) >= self._max_entries:
                self._cache.popitem(last=False)

    def _evict_expired_and_overflow(self, *, inserting_new_key: bool = True) -> None:
        self._evict_expired()
        self._evict_overflow(inserting_new_key=inserting_new_key)

    def set(
        self,
        key: str,
        value: Any,
        ex: Optional[int] = None,
        nx: bool = False,
        *args,
        **kwargs,
    ) -> bool:
        with self._lock:
            self._evict_expired()
            if nx and key in self._cache:
                return False
            self._evict_overflow(inserting_new_key=(key not in self._cache))
            expires_at = (time.monotonic() + ex) if ex is not None and ex > 0 else None
            self._cache[key] = (value, expires_at)
            self._cache.move_to_end(key)
            return True

    def setex(self, key: str, ttl: int, value: Any) -> bool:
        return self.set(key, value, ex=ttl)

    def get(self, key: str, *args, **kwargs) -> Optional[Any]:
        with self._lock:
            entry = self._cache.get(key)
            if entry is None:
                return None
            value, expires_at = entry
            if self._is_expired(expires_at):
                self._cache.pop(key, None)
                return None
            self._cache.move_to_end(key)
            return value

    def incr(self, key: str, ttl: int = 60) -> int:
        with self._lock:
            entry = self._cache.get(key)
            if entry is not None and self._is_expired(entry[1]):
                self._cache.pop(key, None)
                entry = None
            is_new_key = entry is None
            next_val = int(entry[0]) + 1 if entry is not None else 1
            expires_at = entry[1] if entry is not None else (time.monotonic() + ttl)
            self._evict_expired_and_overflow(inserting_new_key=is_new_key)
            self._cache[key] = (next_val, expires_at)
            self._cache.move_to_end(key)
            return next_val

    def delete(self, key: str, *args, **kwargs) -> int:
        with self._lock:
            return 1 if self._cache.pop(key, None) is not None else 0

    def delete_if_equals(self, key: str, expected: Any) -> bool:
        with self._lock:
            entry = self._cache.get(key)
            if entry is None:
                return False
            if entry[0] == expected:
                self._cache.pop(key, None)
                return True
            return False

    def flushdb(self, *args, **kwargs) -> bool:
        with self._lock:
            self._cache.clear()
            return True


class _LazyRedisManager:
    """Manages thread-safe lazy Redis connection with automatic fallback and periodic reconnect."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._redis: Optional[redis.Redis] = None
        self._fallback = InMemoryFallbackCache()
        self._security_fallback = InMemoryFallbackCache(
            max_entries=_MAX_SECURITY_FALLBACK_ENTRIES
        )
        self._last_attempt: float = 0.0

    def get_fallback(self, key: str = "") -> InMemoryFallbackCache:
        """Isolate security denylist keys so rate-limit traffic cannot evict revoked tokens."""
        if key.startswith(CACHE_PREFIX_REVOKED_JTI):
            return self._security_fallback
        return self._fallback

    def _connect(self) -> Optional[redis.Redis]:
        self._last_attempt = time.monotonic()
        if settings.ENVIRONMENT == "testing":
            return None
        try:
            if settings.REDIS_URL:
                client = redis.Redis.from_url(
                    settings.REDIS_URL,
                    decode_responses=True,
                    socket_connect_timeout=REDIS_SOCKET_TIMEOUT_SECONDS,
                    socket_timeout=REDIS_SOCKET_TIMEOUT_SECONDS,
                )
            else:
                client = redis.Redis(
                    host=settings.REDIS_HOST,
                    port=settings.REDIS_PORT,
                    db=settings.REDIS_DB,
                    password=settings.REDIS_PASSWORD or None,
                    decode_responses=True,
                    socket_connect_timeout=REDIS_SOCKET_TIMEOUT_SECONDS,
                    socket_timeout=REDIS_SOCKET_TIMEOUT_SECONDS,
                )
            client.ping()
            logger.info("Connected to Redis successfully")
            return client
        except (redis.RedisError, OSError) as exc:
            logger.warning("Redis unavailable (%s); using bounded in-memory fallback", exc)
            return None

    def get_client(self, key: str = ""):
        with self._lock:
            if self._redis is not None:
                return self._redis
            if time.monotonic() - self._last_attempt >= _RECONNECT_INTERVAL_SECONDS:
                self._redis = self._connect()
                if self._redis is not None:
                    return self._redis
        return self.get_fallback(key)

    def mark_disconnected(self) -> None:
        with self._lock:
            self._redis = None
            self._last_attempt = time.monotonic()

    def ping(self) -> bool:
        client = self.get_client()
        if isinstance(client, InMemoryFallbackCache):
            return False
        try:
            return bool(client.ping())
        except (redis.RedisError, OSError):
            self.mark_disconnected()
            return False


    def reset_fallbacks(self) -> None:
        self._fallback.flushdb()
        self._security_fallback.flushdb()


_manager = _LazyRedisManager()


def reset_fallback_caches() -> None:
    """Clear in-memory fallback caches (primarily for isolated test runs)."""
    _manager.reset_fallbacks()


def ping_redis() -> bool:
    """Return True if a live Redis connection responds to PING."""
    return _manager.ping()


def set_if_absent(key: str, value: Any, ttl: int = DEFAULT_TTL) -> bool:
    """Atomically set key with TTL only if it does not exist (SET NX EX)."""
    client = _manager.get_client(key)
    try:
        serialized_value = json.dumps(value)
        return bool(client.set(key, serialized_value, ex=ttl, nx=True))
    except (redis.RedisError, OSError) as exc:
        if settings.ENVIRONMENT in {"production", "staging"}:
            logger.error(
                "CRITICAL: Redis unavailable for atomic set_if_absent on '%s': %s",
                key,
                exc,
            )
        else:
            logger.warning("Redis set_if_absent failed for '%s': %s; falling back", key, exc)
        _manager.mark_disconnected()
        return _manager.get_fallback(key).set(key, json.dumps(value), ex=ttl, nx=True)
    except (TypeError, ValueError) as exc:
        logger.warning("Failed to serialize cache key '%s': %s", key, exc)
        return False


def delete_if_value_matches(key: str, expected_value: Any) -> bool:
    """Atomically delete key only if its stored JSON value equals expected_value (safe lock release)."""
    client = _manager.get_client(key)
    try:
        serialized_expected = json.dumps(expected_value)
    except (TypeError, ValueError):
        return False

    if isinstance(client, InMemoryFallbackCache):
        return client.delete_if_equals(key, serialized_expected)

    lua_script = """
    if redis.call('get', KEYS[1]) == ARGV[1] then
        return redis.call('del', KEYS[1])
    end
    return 0
    """
    try:
        return bool(client.eval(lua_script, 1, key, serialized_expected))
    except (redis.RedisError, OSError) as exc:
        logger.warning("Redis conditional delete failed for '%s': %s", key, exc)
        _manager.mark_disconnected()
        return _manager.get_fallback(key).delete_if_equals(key, serialized_expected)


def set_cache(key: str, value: Any, ttl: int = DEFAULT_TTL) -> bool:
    """Serialize value as JSON and store it in cache with TTL."""
    client = _manager.get_client(key)
    try:
        serialized_value = json.dumps(value)
        return bool(client.set(key, serialized_value, ex=ttl))
    except (redis.RedisError, OSError) as exc:
        if key.startswith(CACHE_PREFIX_REVOKED_JTI) and settings.ENVIRONMENT in {
            "production",
            "staging",
        }:
            logger.error(
                "CRITICAL: Redis unavailable while storing security denylist key '%s': %s",
                key,
                exc,
            )
        else:
            logger.warning("Redis set failed for '%s': %s; falling back to memory", key, exc)
        _manager.mark_disconnected()
        return _manager.get_fallback(key).set(key, json.dumps(value), ex=ttl)
    except (TypeError, ValueError) as exc:
        logger.warning("Failed to serialize cache key '%s': %s", key, exc)
        return False


def _deserialize_cache_value(raw_value: Any) -> Any:
    if isinstance(raw_value, (dict, list, bool, int, float)):
        return raw_value
    try:
        return json.loads(raw_value)
    except (json.JSONDecodeError, TypeError):
        return raw_value


def get_cache(key: str) -> Optional[Any]:
    """Retrieve and deserialize value from cache."""
    # Security denylist entries recorded during a transient Redis outage must remain
    # honored even after Redis reconnects until their local TTL expires.
    if key.startswith(CACHE_PREFIX_REVOKED_JTI):
        local_revocation = _manager.get_fallback(key).get(key)
        if local_revocation is not None:
            return _deserialize_cache_value(local_revocation)

    client = _manager.get_client(key)
    try:
        raw_value = client.get(key)
    except (redis.RedisError, OSError) as exc:
        logger.warning("Redis get failed for '%s': %s", key, exc)
        _manager.mark_disconnected()
        raw_value = _manager.get_fallback(key).get(key)

    if raw_value is None:
        return None
    return _deserialize_cache_value(raw_value)


def delete_cache(key: str) -> bool:
    """Delete a key from cache and its local fallback layer."""
    fallback_deleted = bool(_manager.get_fallback(key).delete(key))
    client = _manager.get_client(key)
    if isinstance(client, InMemoryFallbackCache):
        return fallback_deleted
    try:
        return bool(client.delete(key)) or fallback_deleted
    except (redis.RedisError, OSError) as exc:
        logger.warning("Redis delete failed for '%s': %s", key, exc)
        _manager.mark_disconnected()
        return fallback_deleted


def incr_with_ttl(key: str, ttl: int = 60) -> int:
    """Increment a counter key with expiration (used for rate limiting)."""
    client = _manager.get_client(key)
    if isinstance(client, InMemoryFallbackCache):
        return client.incr(key, ttl=ttl)
    try:
        pipe = client.pipeline()
        pipe.incr(key)
        pipe.expire(key, ttl, nx=True)
        result = pipe.execute()
        return int(result[0])
    except (redis.RedisError, OSError):
        _manager.mark_disconnected()
        return _manager.get_fallback(key).incr(key, ttl=ttl)


def close_redis() -> None:
    """Gracefully close the active Redis client pool during application shutdown."""
    with _manager._lock:
        if _manager._redis is not None:
            try:
                _manager._redis.close()
            except Exception:
                logger.debug("Ignoring Redis close error during shutdown", exc_info=True)
            _manager._redis = None
