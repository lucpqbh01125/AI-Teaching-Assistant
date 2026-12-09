"""Folder contents listing routes."""

from typing import Optional

from fastapi import APIRouter, Depends, Query

from core.constants import FilterBy, SortBy
from dependencies.deps import PaginationParams, get_current_user, get_pagination
from dependencies.services import get_folder_content_service
from models.user import User
from schemas.folder import FolderContentResponse
from services.interfaces import FolderContentServiceInterface

router = APIRouter()


@router.get("/contents", response_model=FolderContentResponse)
def get_folder_contents(
    folder_id: Optional[int] = Query(default=None, gt=0),
    pagination: PaginationParams = Depends(get_pagination),
    sort_by: SortBy = Query(default=SortBy.DATE_DESC),
    filter_by: FilterBy = Query(default=FilterBy.ALL),
    search: Optional[str] = Query(default=None, max_length=255),
    folder_content_service: FolderContentServiceInterface = Depends(
        get_folder_content_service
    ),
    current_user: User = Depends(get_current_user),
):
    return folder_content_service.get_folder_contents(
        owner_id=current_user.id,
        folder_id=folder_id,
        skip=pagination.skip,
        limit=pagination.limit,
        sort_by=sort_by,
        filter_by=filter_by,
        search=search,
    )
