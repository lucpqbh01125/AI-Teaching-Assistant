"""Document repository contract."""

from abc import abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional, Sequence, Union

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, DEFAULT_TRASH_RETENTION_DAYS
from models.document import Document
from repositories.interfaces.base_repository_interface import BaseRepositoryInterface
from schemas.document import DocumentUpdate


class DocumentRepositoryInterface(BaseRepositoryInterface[Document]):
    @abstractmethod
    def check_name_exists(
        self,
        original_name: str,
        owner_id: int,
        folder_id: Optional[int] = None,
        exclude_document_id: Optional[int] = None,
    ) -> bool:
        raise NotImplementedError

    @abstractmethod
    def create_document(self, document_data: Dict[str, Any], owner_id: int) -> Document:
        raise NotImplementedError

    @abstractmethod
    def get_active(self, document_id: int) -> Optional[Document]:
        raise NotImplementedError

    @abstractmethod
    def list_by_owner(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        *,
        include_deleted: bool = False,
        folder_id: Optional[Union[int, str]] = None,
        load_folder: bool = True,
    ) -> List[Document]:
        raise NotImplementedError

    @abstractmethod
    def count_by_owner(
        self,
        owner_id: int,
        *,
        include_deleted: bool = False,
        folder_id: Optional[Union[int, str]] = None,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def update_document(self, document: Document, document_update: DocumentUpdate) -> Document:
        raise NotImplementedError

    @abstractmethod
    def claim_for_processing(self, document_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    def update_processing_result(
        self,
        document: Document,
        *,
        status: str,
        extracted_text: Optional[str] = None,
        processing_error: Optional[str] = None,
    ) -> Document:
        raise NotImplementedError

    @abstractmethod
    def list_ready_with_text(self, owner_id: int, limit: int = 8) -> List[Document]:
        raise NotImplementedError

    @abstractmethod
    def soft_delete(
        self,
        document: Document,
        *,
        commit: bool = True,
        deleted_at: Optional[datetime] = None,
    ) -> Document:
        raise NotImplementedError

    @abstractmethod
    def restore(
        self,
        document: Document,
        folder_id: Optional[int] = None,
        *,
        set_folder: bool = False,
        commit: bool = True,
    ) -> Document:
        raise NotImplementedError

    @abstractmethod
    def bulk_soft_delete_by_ids(
        self,
        document_ids: Sequence[int],
        *,
        owner_id: int,
        deleted_at: Optional[datetime] = None,
        commit: bool = False,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def bulk_restore_by_ids(
        self,
        document_ids: Sequence[int],
        *,
        owner_id: int,
        commit: bool = False,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def bulk_hard_delete_by_ids(
        self,
        document_ids: Sequence[int],
        *,
        owner_id: int,
        commit: bool = False,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def bulk_hard_delete_by_folder_ids(
        self,
        folder_ids: Sequence[int],
        *,
        owner_id: int,
        commit: bool = False,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def list_trash_by_owner(
        self, owner_id: int, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[Document]:
        raise NotImplementedError

    @abstractmethod
    def count_trash_by_owner(self, owner_id: int) -> int:
        raise NotImplementedError

    @abstractmethod
    def get_trash_by_ids(
        self, document_ids: Sequence[int], owner_id: int
    ) -> Dict[int, Document]:
        raise NotImplementedError

    @abstractmethod
    def list_in_folders(
        self,
        folder_ids: Sequence[int],
        owner_id: Optional[int] = None,
        *,
        is_deleted: Optional[bool] = None,
    ) -> List[Document]:
        raise NotImplementedError

    @abstractmethod
    def list_expired(
        self,
        days: int = DEFAULT_TRASH_RETENTION_DAYS,
        *,
        owner_id: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> List[Document]:
        raise NotImplementedError

    @abstractmethod
    def move_to_folder(self, document: Document, folder_id: Optional[int]) -> Document:
        raise NotImplementedError

    @abstractmethod
    def get_latest_by_owner(self, owner_id: int) -> Optional[Document]:
        raise NotImplementedError
