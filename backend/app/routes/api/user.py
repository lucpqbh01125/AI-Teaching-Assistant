"""User profile routes with strict self-access and admin-only directory listing."""

from typing import List

from fastapi import APIRouter, Depends, Path

from core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from dependencies.deps import (
    PaginationParams,
    get_current_user,
    get_pagination,
    require_admin_user,
)
from dependencies.services import get_user_service
from models.user import User
from schemas.user import UserRead, UserUpdate
from services.interfaces import UserServiceInterface

router = APIRouter()


@router.get("/", response_model=List[UserRead])
def get_all_users(
    pagination: PaginationParams = Depends(get_pagination),
    user_service: UserServiceInterface = Depends(get_user_service),
    _: User = Depends(require_admin_user),
):
    return user_service.list_users(skip=pagination.skip, limit=pagination.limit)


@router.get("/me", response_model=UserRead)
def read_current_user(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/{user_id}", response_model=UserRead)
def read_user(
    user_id: int = Path(..., gt=0),
    user_service: UserServiceInterface = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    if current_user.id != user_id and not getattr(current_user, "is_admin", False):
        raise ForbiddenError("Access denied: You can only view your own profile")
    db_user = user_service.get_user(user_id)
    if db_user is None:
        raise NotFoundError("User not found")
    return db_user


@router.put("/me", response_model=UserRead)
def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    user_service: UserServiceInterface = Depends(get_user_service),
):
    if not user_update.model_dump(exclude_unset=True):
        raise BadRequestError("No valid fields to update")
    return user_service.update_user(current_user, user_update)


@router.patch("/me/profile", response_model=UserRead)
def update_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    user_service: UserServiceInterface = Depends(get_user_service),
):
    if not user_update.model_dump(exclude_unset=True):
        raise BadRequestError("No valid fields to update")
    return user_service.update_user(current_user, user_update)
