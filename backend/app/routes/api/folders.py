"""Folder management routes."""

from typing import Optional

from fastapi import APIRouter, Depends, Path, Query

from core.constants import DEFAULT_TRASH_RETENTION_DAYS, MAX_TRASH_RETENTION_DAYS
from dependencies.deps import PaginationParams, get_current_user, get_pagination
from dependencies.services import get_folder_service
from models.user import User
from schemas.folder import (
    FolderCreate,
    FolderListResponse,
    FolderMove,
    FolderResponse,
    FolderRestoreResponse,
    FolderTrashResponse,
    FolderTreeResponse,
    FolderUpdate,
)
from services.interfaces import FolderServiceInterface

router = APIRouter()


@router.post("/", response_model=FolderRestoreResponse)
def create_folder(
    folder_data: FolderCreate,
    folder_service: FolderServiceInterface = Depends(get_folder_service),
    current_user: User = Depends(get_current_user),
):
    return folder_service.create_folder(folder_data, current_user.id)


@router.get("/", response_model=FolderListResponse)
def get_folders(
    pagination: PaginationParams = Depends(get_pagination),
    parent_id: Optional[int] = Query(default=None, gt=0),
    folder_service: FolderServiceInterface = Depends(get_folder_service),
    current_user: User = Depends(get_current_user),
):
    return folder_service.list_user_folders(
        current_user.id, pagination.skip, pagination.limit, parent_id
    )


@router.get("/tree", response_model=FolderTreeResponse)
def get_folder_tree(
    folder_service: FolderServiceInterface = Depends(get_folder_service),
    current_user: User = Depends(get_current_user),
):
    return folder_service.get_folder_tree(current_user.id)


@router.get("/trash", response_model=FolderTrashResponse)
def get_trash_folders(
    pagination: PaginationParams = Depends(get_pagination),
    folder_service: FolderServiceInterface = Depends(get_folder_service),
    current_user: User = Depends(get_current_user),
):
    return folder_service.list_user_trash_folders(
        current_user.id, pagination.skip, pagination.limit
    )


@router.post("/trash/cleanup")
def cleanup_expired_folders(
    days: int = Query(
        default=DEFAULT_TRASH_RETENTION_DAYS, ge=1, le=MAX_TRASH_RETENTION_DAYS
    ),
    folder_service: FolderServiceInterface = Depends(get_folder_service),
    current_user: User = Depends(get_current_user),
):
    """Permanently delete expired trash folders owned by the current user."""
    return folder_service.cleanup_expired_folders(owner_id=current_user.id, days=days)


@router.get("/{folder_id}", response_model=FolderResponse)
def get_folder_details(
    folder_id: int = Path(..., gt=0),
    folder_service: FolderServiceInterface = Depends(get_folder_service),
    current_user: User = Depends(get_current_user),
):
    return folder_service.get_folder_details(folder_id, current_user.id)


@router.put("/{folder_id}", response_model=FolderRestoreResponse)
def update_folder(
    folder_update: FolderUpdate,
    folder_id: int = Path(..., gt=0),
    folder_service: FolderServiceInterface = Depends(get_folder_service),
    current_user: User = Depends(get_current_user),
):
    return folder_service.update_folder(folder_id, folder_update, current_user.id)


@router.delete("/{folder_id}")
def delete_folder(
    folder_id: int = Path(..., gt=0),
    hard_delete: bool = Query(default=False),
    folder_service: FolderServiceInterface = Depends(get_folder_service),
    current_user: User = Depends(get_current_user),
):
    return folder_service.delete_folder(folder_id, current_user.id, hard_delete)


@router.post("/{folder_id}/restore")
def restore_folder(
    folder_id: int = Path(..., gt=0),
    folder_service: FolderServiceInterface = Depends(get_folder_service),
    current_user: User = Depends(get_current_user),
):
    return folder_service.restore_folder(folder_id, current_user.id)


@router.post("/{folder_id}/move")
def move_folder(
    move_data: FolderMove,
    folder_id: int = Path(..., gt=0),
    folder_service: FolderServiceInterface = Depends(get_folder_service),
    current_user: User = Depends(get_current_user),
):
    return folder_service.move_folder(folder_id, move_data, current_user.id)
