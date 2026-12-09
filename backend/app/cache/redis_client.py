"""Redis cache client with lazy initialization, periodic reconnect, and bounded in-memory fallback."""

import json
import logging
import time
from collections import OrderedDict
from typing import Any, Optional, Tuple

import redis

from core.config import settings

logger = logging.getLogger(__name__)

DEFAULT_TTL = settings.REDIS_DEFAULT_TTL
_RECONNECT_INTERVAL_SECONDS = 30.0
_MAX_FALLBACK_ENTRIES = 2048


class InMemoryFallbackCache:
    """Bounded, TTL-aware in-memory fallback cache used when Redis is unavailable."""

    def __init__(self, max_entries: int = _MAX_FALLBACK_ENTRIES) -> None:
        self._max_entries = max_entries
        self._cache: OrderedDict[str, Tuple[Any, Optional[float]]] = OrderedDict()

    def _is_expired(self, expires_at: Optional[float]) -> bool:
        return expires_at is not None and time.monotonic() >= expires_at

    def _evict_expired_and_overflow(self) -> None:
        now = time.monotonic()
        expired = [k for k, (_, exp) in self._cache.items() if exp is not None and now >= exp]
        for k in expired:
            self._cache.pop(k, None)
        while len(self._cache) >= self._max_entries:
            self._cache.popitem(last=False)

    def set(self, key: str, value: Any, ex: Optional[int] = None, *args, **kwargs) -> bool:
        self._evict_expired_and_overflow()
        expires_at = (time.monotonic() + ex) if ex is not None and ex > 0 else None
        self._cache[key] = (value, expires_at)
        self._cache.move_to_end(key)
        return True

    def setex(self, key: str, ttl: int, value: Any) -> bool:
        return self.set(key, value, ex=ttl)

    def get(self, key: str, *args, **kwargs) -> Optional[Any]:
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
        current = self.get(key)
        next_val = int(current) + 1 if current is not None else 1
        expires_at = self._cache[key][1] if key in self._cache else (time.monotonic() + ttl)
        self._evict_expired_and_overflow()
        self._cache[key] = (next_val, expires_at)
        self._cache.move_to_end(key)
        return next_val

    def delete(self, key: str, *args, **kwargs) -> int:
        return 1 if self._cache.pop(key, None) is not None else 0

    def flushdb(self, *args, **kwargs) -> bool:
        self._cache.clear()
        return True


class _LazyRedisManager:
    """Manages lazy Redis connection with automatic fallback and periodic reconnect."""

    def __init__(self) -> None:
        self._redis: Optional[redis.Redis] = None
        self._fallback = InMemoryFallbackCache()
        self._last_attempt: float = 0.0

    def _connect(self) -> Optional[redis.Redis]:
        self._last_attempt = time.monotonic()
        if settings.ENVIRONMENT == "testing":
            return None
        try:
            if settings.REDIS_URL:
                client = redis.Redis.from_url(
                    settings.REDIS_URL,
                    decode_responses=True,
                    socket_connect_timeout=2,
                    socket_timeout=2,
                )
            else:
                client = redis.Redis(
                    host=settings.REDIS_HOST,
                    port=settings.REDIS_PORT,
                    db=settings.REDIS_DB,
                    password=settings.REDIS_PASSWORD or None,
                    decode_responses=True,
                    socket_connect_timeout=2,
                    socket_timeout=2,
                )
            client.ping()
            logger.info("Connected to Redis successfully")
            return client
        except (redis.RedisError, OSError) as exc:
            logger.warning("Redis unavailable (%s); using bounded in-memory fallback", exc)
            return None

    def get_client(self):
        if self._redis is not None:
            return self._redis
        if time.monotonic() - self._last_attempt >= _RECONNECT_INTERVAL_SECONDS:
            self._redis = self._connect()
            if self._redis is not None:
                return self._redis
        return self._fallback

    def mark_disconnected(self) -> None:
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


_manager = _LazyRedisManager()
redis_client = _manager._fallback  # backward-compatible attribute


def ping_redis() -> bool:
    """Return True if a live Redis connection responds to PING."""
    return _manager.ping()


def set_cache(key: str, value: Any, ttl: int = DEFAULT_TTL) -> bool:
    """Serialize value as JSON and store it in cache with TTL."""
    client = _manager.get_client()
    try:
        serialized_value = json.dumps(value)
        return bool(client.set(key, serialized_value, ex=ttl))
    except (redis.RedisError, OSError) as exc:
        logger.warning("Redis set failed for '%s': %s; falling back to memory", key, exc)
        _manager.mark_disconnected()
        return _manager._fallback.set(key, json.dumps(value), ex=ttl)
    except (TypeError, ValueError) as exc:
        logger.warning("Failed to serialize cache key '%s': %s", key, exc)
        return False


def get_cache(key: str) -> Optional[Any]:
    """Retrieve and deserialize value from cache."""
    client = _manager.get_client()
    try:
        raw_value = client.get(key)
    except (redis.RedisError, OSError) as exc:
        logger.warning("Redis get failed for '%s': %s", key, exc)
        _manager.mark_disconnected()
        raw_value = _manager._fallback.get(key)

    if raw_value is None:
        return None
    if isinstance(raw_value, (dict, list, bool, int, float)):
        return raw_value
    try:
        return json.loads(raw_value)
    except (json.JSONDecodeError, TypeError):
        return raw_value


def delete_cache(key: str) -> bool:
    """Delete a key from cache."""
    client = _manager.get_client()
    try:
        return bool(client.delete(key))
    except (redis.RedisError, OSError) as exc:
        logger.warning("Redis delete failed for '%s': %s", key, exc)
        _manager.mark_disconnected()
        return bool(_manager._fallback.delete(key))


def incr_with_ttl(key: str, ttl: int = 60) -> int:
    """Increment a counter key with expiration (used for rate limiting)."""
    client = _manager.get_client()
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
        return _manager._fallback.incr(key, ttl=ttl)
