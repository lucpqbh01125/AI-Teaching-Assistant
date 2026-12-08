"""Folder service contract."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, DEFAULT_TRASH_RETENTION_DAYS
from schemas.folder import (
    FolderCreate,
    FolderListResponse,
    FolderMove,
    FolderResponse,
    FolderTrashResponse,
    FolderTreeResponse,
    FolderUpdate,
)


class FolderServiceInterface(ABC):
    @abstractmethod
    def create_folder(self, folder_data: FolderCreate, owner_id: int) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def list_user_folders(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        parent_id: Optional[int] = None,
    ) -> FolderListResponse:
        raise NotImplementedError

    @abstractmethod
    def get_folder_tree(self, owner_id: int) -> FolderTreeResponse:
        raise NotImplementedError

    @abstractmethod
    def get_folder_details(self, folder_id: int, owner_id: int) -> FolderResponse:
        raise NotImplementedError

    @abstractmethod
    def update_folder(
        self,
        folder_id: int,
        folder_update: FolderUpdate,
        owner_id: int,
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def delete_folder(
        self,
        folder_id: int,
        owner_id: int,
        hard_delete: bool = False,
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def restore_folder(self, folder_id: int, owner_id: int) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def list_user_trash_folders(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> FolderTrashResponse:
        raise NotImplementedError

    @abstractmethod
    def move_folder(
        self,
        folder_id: int,
        move_data: FolderMove,
        owner_id: int,
    ) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def cleanup_expired_folders(
        self,
        *,
        owner_id: Optional[int] = None,
        days: int = DEFAULT_TRASH_RETENTION_DAYS,
    ) -> Dict[str, Any]:
        raise NotImplementedError
