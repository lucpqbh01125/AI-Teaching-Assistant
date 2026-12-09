"""Folder repository contract."""

from abc import abstractmethod
from datetime import datetime
from typing import Dict, List, Optional, Sequence

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, DEFAULT_TRASH_RETENTION_DAYS
from models.folder import Folder
from repositories.interfaces.base_repository_interface import BaseRepositoryInterface
from schemas.folder import FolderCreate, FolderUpdate


class FolderRepositoryInterface(BaseRepositoryInterface[Folder]):
    @abstractmethod
    def check_name_exists(
        self,
        name: str,
        owner_id: int,
        parent_id: Optional[int] = None,
        exclude_folder_id: Optional[int] = None,
    ) -> bool:
        raise NotImplementedError

    @abstractmethod
    def create_folder(self, folder_data: FolderCreate, owner_id: int) -> Folder:
        raise NotImplementedError

    @abstractmethod
    def get_active(self, folder_id: int) -> Optional[Folder]:
        raise NotImplementedError

    @abstractmethod
    def list_all_active_by_owner(
        self, owner_id: int, *, for_update: bool = False
    ) -> List[Folder]:
        raise NotImplementedError

    @abstractmethod
    def list_all_by_owner(self, owner_id: int) -> List[Folder]:
        raise NotImplementedError

    @abstractmethod
    def list_by_owner(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        *,
        include_deleted: bool = False,
        parent_id: Optional[int] = None,
    ) -> List[Folder]:
        raise NotImplementedError

    @abstractmethod
    def count_by_owner(
        self,
        owner_id: int,
        *,
        include_deleted: bool = False,
        parent_id: Optional[int] = None,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def update_folder(self, folder: Folder, folder_update: FolderUpdate) -> Folder:
        raise NotImplementedError

    @abstractmethod
    def soft_delete(
        self, folder: Folder, *, commit: bool = True, deleted_at: Optional[datetime] = None
    ) -> Folder:
        raise NotImplementedError

    @abstractmethod
    def restore(
        self,
        folder: Folder,
        *,
        parent_id: Optional[int] = None,
        set_parent: bool = False,
        commit: bool = True,
    ) -> Folder:
        raise NotImplementedError

    @abstractmethod
    def bulk_soft_delete_by_ids(
        self,
        folder_ids: Sequence[int],
        *,
        owner_id: int,
        deleted_at: Optional[datetime] = None,
        commit: bool = False,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def bulk_restore_by_ids(
        self,
        folder_ids: Sequence[int],
        *,
        owner_id: int,
        commit: bool = False,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def bulk_hard_delete_by_ids(
        self,
        folder_ids: Sequence[int],
        *,
        owner_id: int,
        commit: bool = False,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def get_document_counts_by_folder(
        self,
        owner_id: int,
        folder_ids: Optional[Sequence[int]] = None,
        *,
        is_deleted: Optional[bool] = False,
    ) -> Dict[int, int]:
        raise NotImplementedError

    @abstractmethod
    def get_document_sizes_by_folder(self, owner_id: int) -> Dict[int, int]:
        raise NotImplementedError

    @abstractmethod
    def get_subfolder_counts_by_parent(
        self,
        owner_id: int,
        parent_ids: Optional[Sequence[int]] = None,
        *,
        is_deleted: Optional[bool] = False,
    ) -> Dict[int, int]:
        raise NotImplementedError

    @abstractmethod
    def list_trash_by_owner(
        self, owner_id: int, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[Folder]:
        raise NotImplementedError

    @abstractmethod
    def count_trash_by_owner(self, owner_id: int) -> int:
        raise NotImplementedError

    @abstractmethod
    def get_trash_by_ids(
        self, folder_ids: Sequence[int], owner_id: int
    ) -> Dict[int, Folder]:
        raise NotImplementedError

    @abstractmethod
    def list_expired(
        self,
        days: int = DEFAULT_TRASH_RETENTION_DAYS,
        *,
        owner_id: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> List[Folder]:
        raise NotImplementedError
