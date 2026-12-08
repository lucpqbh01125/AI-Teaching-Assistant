"""Centralized timezone-aware UTC datetime utilities."""

from datetime import datetime, timedelta, timezone
from typing import Optional

from core.constants import DEFAULT_TIMEZONE_OFFSET_HOURS


def utc_now() -> datetime:
    """Return current timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


def to_utc(dt: datetime) -> datetime:
    """Normalize a naive or aware datetime into timezone-aware UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def is_future(dt: Optional[datetime], reference: Optional[datetime] = None) -> bool:
    """Safely compare a datetime against UTC now (or reference) without tz mismatch."""
    if dt is None:
        return False
    ref = to_utc(reference) if reference is not None else utc_now()
    return to_utc(dt) > ref


def local_now(offset_hours: int = DEFAULT_TIMEZONE_OFFSET_HOURS) -> datetime:
    """Return current datetime in the configured fixed-offset timezone."""
    return datetime.now(timezone(timedelta(hours=offset_hours)))
