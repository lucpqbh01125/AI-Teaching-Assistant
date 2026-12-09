"""Document service contract."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Union

from fastapi import UploadFile

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, DEFAULT_TRASH_RETENTION_DAYS
from schemas.document import (
    DocumentListResponse,
    DocumentResponse,
    DocumentRestoreRequest,
    DocumentTrashResponse,
    DocumentUpdate,
)


class DocumentServiceInterface(ABC):
    @abstractmethod
    def upload_document(
        self,
        file: UploadFile,
        owner_id: int,
        folder_id: Optional[int] = None,
    ) -> DocumentResponse:
        raise NotImplementedError

    @abstractmethod
    def list_user_documents(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        folder_id: Optional[Union[int, str]] = None,
    ) -> DocumentListResponse:
        raise NotImplementedError

    @abstractmethod
    def get_document(self, document_id: int, owner_id: int) -> DocumentResponse:
        raise NotImplementedError

    @abstractmethod
    def update_document(
        self,
        document_id: int,
        document_update: DocumentUpdate,
        owner_id: int,
    ) -> DocumentResponse:
        raise NotImplementedError

    @abstractmethod
    def delete_document(
        self,
        document_id: int,
        owner_id: int,
        hard_delete: bool = False,
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def download_document(self, document_id: int, owner_id: int) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def download_latest_document(self, owner_id: int) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def check_latest_download_cache(self, owner_id: int) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def clear_latest_download_cache(self, owner_id: int) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def process_document(
        self, document_id: int, owner_id: int, *, run_sync: bool = True
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def list_user_trash_documents(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> DocumentTrashResponse:
        raise NotImplementedError

    @abstractmethod
    def restore_document(
        self,
        document_id: int,
        owner_id: int,
        restore_request: DocumentRestoreRequest,
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def cleanup_expired_documents(
        self,
        *,
        owner_id: Optional[int] = None,
        days: int = DEFAULT_TRASH_RETENTION_DAYS,
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def move_document_to_folder(
        self,
        document_id: int,
        owner_id: int,
        folder_id: Optional[int],
    ) -> Dict[str, Any]:
        raise NotImplementedError
