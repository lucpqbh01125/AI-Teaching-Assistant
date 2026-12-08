"""Secure user-scoped file storage service with path traversal protection."""

import logging
import os
import shutil
import uuid
from pathlib import Path
from typing import Any, Dict, List

from fastapi import UploadFile

from core.config import settings
from core.constants import DEFAULT_CONTENT_TYPE
from core.exceptions import BadRequestError
from services.interfaces.file_service_interface import FileServiceInterface
from utils.file_handler import (
    delete_file as unlink_file,
    get_file_extension,
    get_file_size,
    resolve_safe_path,
    sanitize_filename,
    validate_file,
)

logger = logging.getLogger(__name__)


def _get_user_upload_root(user_id: int) -> Path:
    root = (settings.UPLOAD_DIR / f"user_{user_id}").resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


class FileService(FileServiceInterface):
    def save_file_to_subfolder(
        self,
        file: UploadFile,
        *,
        user_id: int,
        subfolder: str = "",
    ) -> Dict[str, Any]:
        """Validate and store an uploaded file strictly inside the user's upload sandbox."""
        error_message = validate_file(file)
        if error_message:
            raise BadRequestError(error_message)

        user_root = _get_user_upload_root(user_id)
        target_dir = resolve_safe_path(user_root, subfolder) if subfolder else user_root
        target_dir.mkdir(parents=True, exist_ok=True)

        safe_original_name = sanitize_filename(file.filename)
        extension = get_file_extension(safe_original_name)
        unique_filename = f"{uuid.uuid4().hex}{extension}"
        file_path = resolve_safe_path(target_dir, unique_filename)

        file.file.seek(0)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        file.file.seek(0)

        relative_path = file_path.relative_to(user_root).as_posix()
        return {
            "filename": unique_filename,
            "original_filename": safe_original_name,
            "content_type": file.content_type or DEFAULT_CONTENT_TYPE,
            "size": get_file_size(file),
            "path": relative_path,
        }

    def delete_file(self, file_path: str, *, user_id: int) -> bool:
        """Safely delete a file inside the user's upload directory."""
        user_root = _get_user_upload_root(user_id)
        full_path = resolve_safe_path(user_root, file_path)
        if full_path == user_root or not full_path.exists() or not full_path.is_file():
            return False
        return unlink_file(str(full_path))

    def list_files(self, *, user_id: int, subfolder: str = "") -> List[Dict[str, Any]]:
        """List files inside the user's upload directory (or safe subfolder)."""
        user_root = _get_user_upload_root(user_id)
        directory = resolve_safe_path(user_root, subfolder) if subfolder else user_root
        if not directory.exists() or not directory.is_dir():
            return []

        files: List[Dict[str, Any]] = []
        for entry in sorted(directory.iterdir(), key=lambda p: p.name.lower()):
            if entry.is_file():
                files.append(
                    {
                        "filename": entry.name,
                        "path": entry.relative_to(user_root).as_posix(),
                        "size": os.path.getsize(entry),
                        "extension": get_file_extension(entry.name),
                    }
                )
        return files
