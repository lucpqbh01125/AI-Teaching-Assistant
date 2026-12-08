"""User-scoped file storage service contract."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List

from fastapi import UploadFile


class FileServiceInterface(ABC):
    @abstractmethod
    def save_file_to_subfolder(
        self,
        file: UploadFile,
        *,
        user_id: int,
        subfolder: str = "",
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def delete_file(self, file_path: str, *, user_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    def list_files(self, *, user_id: int, subfolder: str = "") -> List[Dict[str, Any]]:
        raise NotImplementedError
