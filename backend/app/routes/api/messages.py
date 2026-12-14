"""Message routes with strict owner_id scoping on every operation."""

from typing import List

from fastapi import APIRouter, Depends, Path, status

from dependencies.deps import PaginationParams, get_current_user, get_pagination
from dependencies.services import get_message_service
from models.user import User
from schemas.message import MessageCreate, MessageRead, MessageSearch, MessageUpdate
from services.interfaces import MessageServiceInterface

router = APIRouter()


@router.post("/", response_model=MessageRead, status_code=status.HTTP_201_CREATED)
def create_message(
    message: MessageCreate,
    message_service: MessageServiceInterface = Depends(get_message_service),
    current_user: User = Depends(get_current_user),
):
    return message_service.create_new_message(message, owner_id=current_user.id)


@router.get("/", response_model=List[MessageRead])
def get_all_messages(
    pagination: PaginationParams = Depends(get_pagination),
    message_service: MessageServiceInterface = Depends(get_message_service),
    current_user: User = Depends(get_current_user),
):
    return message_service.get_all_messages(
        owner_id=current_user.id, skip=pagination.skip, limit=pagination.limit
    )


@router.get("/thread/{thread_id}", response_model=List[MessageRead])
def get_messages_by_thread(
    thread_id: str = Path(..., min_length=1, max_length=255),
    pagination: PaginationParams = Depends(get_pagination),
    message_service: MessageServiceInterface = Depends(get_message_service),
    current_user: User = Depends(get_current_user),
):
    return message_service.get_thread_messages(
        thread_id, owner_id=current_user.id, skip=pagination.skip, limit=pagination.limit
    )


@router.get("/thread/{thread_id}/count")
def get_thread_message_count(
    thread_id: str = Path(..., min_length=1, max_length=255),
    message_service: MessageServiceInterface = Depends(get_message_service),
    current_user: User = Depends(get_current_user),
):
    count = message_service.get_thread_message_count(thread_id, owner_id=current_user.id)
    return {"thread_id": thread_id, "message_count": count}


@router.post("/search")
def search_message(
    search_data: MessageSearch,
    message_service: MessageServiceInterface = Depends(get_message_service),
    current_user: User = Depends(get_current_user),
):
    result = message_service.search_message_by_content_and_dname(
        owner_id=current_user.id, content=search_data.content, dName=search_data.dName
    )
    if result is not None:
        return result
    return {"success": False, "message": "No matching message found"}


@router.get("/{message_id}", response_model=MessageRead)
def get_message(
    message_id: int = Path(..., gt=0),
    message_service: MessageServiceInterface = Depends(get_message_service),
    current_user: User = Depends(get_current_user),
):
    return message_service.get_message_by_id(message_id, owner_id=current_user.id)


@router.put("/{message_id}", response_model=MessageRead)
def update_message(
    message_update: MessageUpdate,
    message_id: int = Path(..., gt=0),
    message_service: MessageServiceInterface = Depends(get_message_service),
    current_user: User = Depends(get_current_user),
):
    return message_service.update_message_by_id(
        message_id, owner_id=current_user.id, message_update=message_update
    )


@router.delete("/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_message(
    message_id: int = Path(..., gt=0),
    message_service: MessageServiceInterface = Depends(get_message_service),
    current_user: User = Depends(get_current_user),
):
    message_service.delete_message_by_id(message_id, owner_id=current_user.id)
    return None
