"""Redis cache client with lazy initialization and TTL-aware in-memory fallback."""

import json
import logging
import time
from typing import Any, Dict, Optional, Tuple

import redis

from core.config import settings

logger = logging.getLogger(__name__)

DEFAULT_TTL = settings.REDIS_DEFAULT_TTL


class InMemoryFallbackCache:
    """TTL-aware in-memory fallback cache used when Redis is unavailable."""

    def __init__(self) -> None:
        self._cache: Dict[str, Tuple[Any, Optional[float]]] = {}

    def _is_expired(self, expires_at: Optional[float]) -> bool:
        return expires_at is not None and time.monotonic() >= expires_at

    def set(self, key: str, value: Any, ex: Optional[int] = None, *args, **kwargs) -> bool:
        expires_at = (time.monotonic() + ex) if ex is not None and ex > 0 else None
        self._cache[key] = (value, expires_at)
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
        return value

    def delete(self, key: str, *args, **kwargs) -> int:
        return 1 if self._cache.pop(key, None) is not None else 0

    def flushdb(self, *args, **kwargs) -> bool:
        self._cache.clear()
        return True


def _create_redis_client():
    password = settings.REDIS_PASSWORD or None
    try:
        client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=password,
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2,
        )
        client.ping()
        logger.info("Connected to Redis at %s:%s", settings.REDIS_HOST, settings.REDIS_PORT)
        return client
    except (redis.RedisError, OSError) as exc:
        logger.warning("Redis unavailable (%s); falling back to in-memory cache", exc)
        return InMemoryFallbackCache()


redis_client = _create_redis_client()


def set_cache(key: str, value: Any, ttl: int = DEFAULT_TTL) -> bool:
    """Serialize value as JSON and store it in cache with TTL."""
    try:
        serialized_value = json.dumps(value)
        return bool(redis_client.set(key, serialized_value, ex=ttl))
    except (redis.RedisError, TypeError, ValueError) as exc:
        logger.warning("Failed to set cache key '%s': %s", key, exc)
        return False


def get_cache(key: str) -> Optional[Any]:
    """Retrieve and deserialize value from cache."""
    try:
        raw_value = redis_client.get(key)
        if raw_value is None:
            return None
        try:
            return json.loads(raw_value)
        except (json.JSONDecodeError, TypeError):
            return raw_value
    except redis.RedisError as exc:
        logger.warning("Failed to get cache key '%s': %s", key, exc)
        return None


def delete_cache(key: str) -> bool:
    """Delete a key from cache."""
    try:
        return bool(redis_client.delete(key))
    except redis.RedisError as exc:
        logger.warning("Failed to delete cache key '%s': %s", key, exc)
        return False
