"""System utility & diagnostic routes with internal-key protection for cache clearing."""

from fastapi import APIRouter, Depends, File, UploadFile

from cache.redis_client import delete_cache, get_cache, set_cache
from core.constants import CACHE_KEY_SERVER_TIME, CACHE_TTL_SERVER_TIME
from dependencies.deps import get_current_user, require_internal_api_key
from models.user import User
from utils.datetime_utils import utc_now
from utils.file_handler import sanitize_filename, validate_file

router = APIRouter()


@router.get("/server-time")
def get_server_time():
    cached_data = get_cache(CACHE_KEY_SERVER_TIME)
    if isinstance(cached_data, dict):
        return {**cached_data, "from_cache": True}

    current_time = utc_now()
    result = {
        "current_time": current_time.strftime("%Y-%m-%d %H:%M:%S"),
        "timestamp": int(current_time.timestamp()),
        "timezone": str(current_time.tzinfo),
        "from_cache": False,
    }
    set_cache(CACHE_KEY_SERVER_TIME, result, ttl=CACHE_TTL_SERVER_TIME)
    return result


@router.delete("/clear-cache/{key}")
def clear_specific_cache(
    key: str,
    _: bool = Depends(require_internal_api_key),
):
    success = delete_cache(key)
    return {"success": success, "message": f"Cleared cache key: {key}"}


@router.post("/validate-file")
def validate_file_endpoint(
    file: UploadFile = File(...),
    _: User = Depends(get_current_user),
):
    error_message = validate_file(file)
    is_valid = error_message is None
    return {
        "valid": is_valid,
        "filename": sanitize_filename(file.filename),
        "content_type": file.content_type,
        "error_message": None if is_valid else error_message,
    }
