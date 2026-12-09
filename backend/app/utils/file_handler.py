"""Shared file validation (extension + magic bytes + streaming size), safe path resolution, and storage."""

import logging
import os
import uuid
from pathlib import Path
from typing import Optional, Tuple

from fastapi import UploadFile

from core.config import settings
from core.constants import (
    BYTES_PER_KB,
    DEFAULT_CONTENT_TYPE,
    EXTENSION_MEDIA_TYPES,
    FILE_SIZE_UNITS,
    FILE_TYPE_MAPPING,
    FILE_UPLOAD_CHUNK_SIZE,
    FORBIDDEN_EXTENSIONS,
    UNKNOWN_FILE_TYPE,
)
from core.exceptions import BadRequestError

logger = logging.getLogger(__name__)

# Magic-byte signatures by file extension
_OLE2_SIGNATURE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
_MAGIC_SIGNATURES = {
    ".pdf": (b"%PDF-",),
    ".docx": (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"),
    ".doc": (_OLE2_SIGNATURE,),
    ".pptx": (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"),
    ".ppt": (_OLE2_SIGNATURE,),
    ".xlsx": (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"),
    ".xls": (_OLE2_SIGNATURE,),
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".jpg": (b"\xff\xd8\xff",),
    ".jpeg": (b"\xff\xd8\xff",),
    ".webp": (b"RIFF",),
}
_TEXT_PROBE_BYTES = 4096


def sanitize_filename(filename: Optional[str]) -> str:
    """Strip directory components (both POSIX and Windows), null bytes, and control chars."""
    if not filename:
        return ""
    cleaned = "".join(ch for ch in filename if ord(ch) >= 32 and ord(ch) != 127)
    cleaned = cleaned.replace("\\", "/").strip()
    name = Path(cleaned).name.strip()
    if name in {"", ".", ".."}:
        return ""
    return name


def get_safe_media_type(filename: Optional[str]) -> str:
    """Derive a safe server-side Content-Type strictly from the validated file extension."""
    ext = get_file_extension(filename)
    return EXTENSION_MEDIA_TYPES.get(ext, DEFAULT_CONTENT_TYPE)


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


def resolve_stored_file_path(stored_path: Optional[str]) -> Optional[Path]:
    """
    Resolve a document's stored file_path (relative or legacy absolute) safely within UPLOAD_DIR.
    Returns None if the path escapes UPLOAD_DIR or is empty.
    """
    if not stored_path or "\x00" in stored_path:
        return None
    base_resolved = settings.UPLOAD_DIR.resolve()
    raw = Path(stored_path)
    try:
        candidate = raw.resolve() if raw.is_absolute() else (base_resolved / raw).resolve()
    except (OSError, ValueError):
        return None
    if candidate != base_resolved and base_resolved not in candidate.parents:
        logger.warning("Blocked file access outside UPLOAD_DIR: %s", stored_path)
        return None
    return candidate


def get_file_size(file: UploadFile) -> int:
    """Determine UploadFile size in bytes without losing the stream position."""
    current_position = file.file.tell()
    file.file.seek(0, os.SEEK_END)
    size = file.file.tell()
    file.file.seek(current_position)
    return size


def _validate_magic_bytes(file: UploadFile, ext: str) -> Optional[str]:
    """Verify that the uploaded file header matches its declared extension."""
    pos = file.file.tell()
    file.file.seek(0)
    probe_size = _TEXT_PROBE_BYTES if ext == ".txt" else 32
    header = file.file.read(probe_size)
    file.file.seek(pos)

    if not header:
        return "Uploaded file cannot be empty"

    if ext == ".txt":
        if b"\x00" in header:
            return "Invalid text file content (binary bytes detected)"
        return None

    expected = _MAGIC_SIGNATURES.get(ext)
    if expected is None:
        return None

    if not any(header.startswith(sig) for sig in expected):
        return f"File content does not match the declared '{ext}' format"
    if ext == ".webp" and header[8:12] != b"WEBP":
        return "File content does not match the declared '.webp' format"
    return None


def validate_file(file: UploadFile) -> Optional[str]:
    """Validate uploaded file name, extension, magic bytes, and size against settings."""
    safe_name = sanitize_filename(file.filename)
    if not safe_name:
        return "Filename is required"

    ext = get_file_extension(safe_name)
    if ext in FORBIDDEN_EXTENSIONS or ext not in settings.ALLOWED_EXTENSIONS:
        allowed = ", ".join(settings.ALLOWED_EXTENSIONS)
        return f"Unsupported file format. Allowed formats: {allowed}"

    size = get_file_size(file)
    if size <= 0:
        return "Uploaded file cannot be empty"
    if size > settings.MAX_FILE_SIZE:
        max_mb = settings.MAX_FILE_SIZE / (1024 * 1024)
        return f"File size exceeds maximum limit of {max_mb:.1f}MB"

    return _validate_magic_bytes(file, ext)


def stream_upload_to_path(file: UploadFile, dest_path: Path, max_size: Optional[int] = None) -> int:
    """Stream an UploadFile to `dest_path` enforcing max byte size and cleaning up partial files on error."""
    limit = max_size if max_size is not None else settings.MAX_FILE_SIZE
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    file.file.seek(0)
    bytes_written = 0
    try:
        with open(dest_path, "wb") as buffer:
            while True:
                chunk = file.file.read(FILE_UPLOAD_CHUNK_SIZE)
                if not chunk:
                    break
                bytes_written += len(chunk)
                if bytes_written > limit:
                    raise BadRequestError(
                        f"File size exceeds maximum limit of {limit / (1024 * 1024):.1f}MB"
                    )
                buffer.write(chunk)
    except Exception:
        if dest_path.exists():
            dest_path.unlink(missing_ok=True)
        raise
    return bytes_written


def save_file(file: UploadFile, user_id: int, *, skip_validation: bool = False) -> Tuple[str, int]:
    """
    Validate and save an uploaded document with a collision-free UUID filename.
    Returns (relative_file_path, bytes_written).
    """
    if not skip_validation:
        error = validate_file(file)
        if error:
            raise BadRequestError(error)

    upload_dir = settings.UPLOAD_DIR.resolve()
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = get_file_extension(file.filename)
    unique_filename = f"{user_id}_{uuid.uuid4().hex}{ext}"
    full_path = resolve_safe_path(upload_dir, unique_filename)

    bytes_written = stream_upload_to_path(file, full_path)
    return unique_filename, bytes_written


def delete_file(file_path: Optional[str]) -> bool:
    """Delete a file strictly inside UPLOAD_DIR safely."""
    resolved = resolve_stored_file_path(file_path)
    if resolved is None:
        return False
    try:
        if resolved.exists() and resolved.is_file():
            resolved.unlink()
            return True
        return False
    except OSError as exc:
        logger.warning("Failed to delete file '%s': %s", file_path, exc)
        return False
