"""System utility & diagnostic routes with internal-key protection for cache clearing."""

from fastapi import APIRouter, Depends, File, Path, UploadFile

from cache.redis_client import delete_cache
from core.constants import PROTECTED_CACHE_KEY_PREFIXES
from core.exceptions import BadRequestError
from dependencies.deps import get_current_user, require_internal_api_key
from models.user import User
from utils.datetime_utils import utc_now
from utils.file_handler import get_safe_media_type, sanitize_filename, validate_file

router = APIRouter()


@router.get("/server-time")
def get_server_time():
    """Return real-time UTC server timestamp (never stale-cached)."""
    current_time = utc_now()
    return {
        "current_time": current_time.strftime("%Y-%m-%d %H:%M:%S"),
        "timestamp": int(current_time.timestamp()),
        "timezone": str(current_time.tzinfo),
        "from_cache": False,
    }


@router.delete("/clear-cache/{key}")
def clear_specific_cache(
    key: str = Path(..., min_length=1, max_length=255, pattern=r"^[A-Za-z0-9:._-]+$"),
    _: bool = Depends(require_internal_api_key),
):
    if key.startswith(PROTECTED_CACHE_KEY_PREFIXES):
        raise BadRequestError("Protected security or scheduler cache keys cannot be cleared directly")
    success = delete_cache(key)
    return {"success": success, "message": f"Cleared cache key: {key}"}


@router.post("/validate-file")
def validate_file_endpoint(
    file: UploadFile = File(...),
    _: User = Depends(get_current_user),
):
    error_message = validate_file(file)
    is_valid = error_message is None
    safe_name = sanitize_filename(file.filename)
    return {
        "valid": is_valid,
        "filename": safe_name,
        "content_type": get_safe_media_type(safe_name),
        "error_message": None if is_valid else error_message,
    }
