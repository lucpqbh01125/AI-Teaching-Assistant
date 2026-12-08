"""Shared file validation, path safety, storage, and formatting helpers."""

import logging
import os
import shutil
import uuid
from pathlib import Path
from typing import Optional

from fastapi import UploadFile

from core.config import settings
from core.constants import (
    BYTES_PER_KB,
    FILE_SIZE_UNITS,
    FILE_TYPE_MAPPING,
    UNKNOWN_FILE_TYPE,
)
from core.exceptions import BadRequestError

logger = logging.getLogger(__name__)


def sanitize_filename(filename: Optional[str]) -> str:
    """Strip directory components and null bytes from a user-supplied filename."""
    if not filename:
        return ""
    cleaned = filename.replace("\x00", "").strip()
    return Path(cleaned).name


def get_file_extension(filename: Optional[str]) -> str:
    """Return lowercase file extension including leading dot (e.g. '.pdf')."""
    safe_name = sanitize_filename(filename)
    if not safe_name:
        return ""
    return os.path.splitext(safe_name)[1].lower()


def get_file_type_label(filename: Optional[str]) -> str:
    """Map filename extension to a display file type label (PDF, DOCX, ...)."""
    ext = get_file_extension(filename).lstrip(".")
    if not ext:
        return UNKNOWN_FILE_TYPE
    return FILE_TYPE_MAPPING.get(ext, ext.upper())


def format_file_size(size_bytes: Optional[int]) -> str:
    """Convert byte size to human-readable representation."""
    if not size_bytes or size_bytes <= 0:
        return "0 B"
    size = float(size_bytes)
    unit_index = 0
    while size >= BYTES_PER_KB and unit_index < len(FILE_SIZE_UNITS) - 1:
        size /= BYTES_PER_KB
        unit_index += 1
    if unit_index == 0:
        return f"{int(size)} {FILE_SIZE_UNITS[unit_index]}"
    return f"{size:.1f} {FILE_SIZE_UNITS[unit_index]}"


def resolve_safe_path(base_dir: Path, relative_path: str) -> Path:
    """
    Resolve `relative_path` inside `base_dir` while blocking path traversal (`..`, absolute paths, null bytes).
    """
    if "\x00" in relative_path:
        raise BadRequestError("Invalid path")

    base_resolved = base_dir.resolve()
    normalized_rel = relative_path.strip().lstrip("/\\")
    candidate = (base_resolved / normalized_rel).resolve()

    if candidate != base_resolved and base_resolved not in candidate.parents:
        raise BadRequestError("Access outside upload directory is not allowed")

    return candidate


def get_file_size(file: UploadFile) -> int:
    """Determine UploadFile size in bytes without losing the stream position."""
    current_position = file.file.tell()
    file.file.seek(0, os.SEEK_END)
    size = file.file.tell()
    file.file.seek(current_position)
    return size


def validate_file(file: UploadFile) -> Optional[str]:
    """Validate uploaded file name, extension, and size against settings."""
    safe_name = sanitize_filename(file.filename)
    if not safe_name:
        return "Filename is required"

    ext = get_file_extension(safe_name)
    if ext not in settings.ALLOWED_EXTENSIONS:
        allowed = ", ".join(settings.ALLOWED_EXTENSIONS)
        return f"Unsupported file format. Allowed formats: {allowed}"

    size = get_file_size(file)
    if size <= 0:
        return "Uploaded file cannot be empty"
    if size > settings.MAX_FILE_SIZE:
        max_mb = settings.MAX_FILE_SIZE / (1024 * 1024)
        return f"File size exceeds maximum limit of {max_mb:.1f}MB"

    return None


def save_file(file: UploadFile, user_id: int) -> str:
    """Validate and save an uploaded document with a collision-free UUID filename."""
    error = validate_file(file)
    if error:
        raise BadRequestError(error)

    upload_dir = settings.UPLOAD_DIR
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = get_file_extension(file.filename)
    unique_filename = f"{user_id}_{uuid.uuid4().hex}{ext}"
    file_path = upload_dir / unique_filename

    file.file.seek(0)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return str(file_path)


def delete_file(file_path: Optional[str]) -> bool:
    """Delete a file from disk safely, logging any unexpected filesystem errors."""
    if not file_path:
        return False
    try:
        path = Path(file_path)
        if path.exists() and path.is_file():
            path.unlink()
            return True
        return False
    except OSError as exc:
        logger.warning("Failed to delete file '%s': %s", file_path, exc)
        return False
