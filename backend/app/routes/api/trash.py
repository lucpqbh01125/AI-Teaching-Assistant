"""Trash bulk operation and empty-trash routes."""

from fastapi import APIRouter, Depends

from dependencies.deps import get_current_user
from dependencies.services import get_trash_service
from models.user import User
from schemas.trash import BulkHardDeleteRequest, BulkHardDeleteResponse
from services.interfaces import TrashServiceInterface

router = APIRouter()


@router.delete("/items", response_model=BulkHardDeleteResponse)
def bulk_hard_delete_trash_items(
    delete_request: BulkHardDeleteRequest,
    trash_service: TrashServiceInterface = Depends(get_trash_service),
    current_user: User = Depends(get_current_user),
):
    return trash_service.bulk_hard_delete_trash_items(current_user.id, delete_request)


@router.delete("/empty")
def empty_trash(
    trash_service: TrashServiceInterface = Depends(get_trash_service),
    current_user: User = Depends(get_current_user),
):
    return trash_service.empty_trash(current_user.id)
