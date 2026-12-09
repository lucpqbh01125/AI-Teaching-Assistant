"""Support ticket routes delegating all business and persistence logic to SupportServiceInterface."""

from fastapi import APIRouter, Depends, status

from dependencies.deps import PaginationParams, get_current_user, get_pagination
from dependencies.services import get_support_service
from models.user import User
from schemas.support import (
    SupportTicketCreate,
    SupportTicketListResponse,
    SupportTicketResponse,
)
from services.interfaces import SupportServiceInterface

router = APIRouter()


@router.post(
    "/tickets",
    response_model=SupportTicketResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_support_ticket(
    payload: SupportTicketCreate,
    support_service: SupportServiceInterface = Depends(get_support_service),
    current_user: User = Depends(get_current_user),
):
    return support_service.create_ticket(current_user.id, payload)


@router.get("/tickets", response_model=SupportTicketListResponse)
def list_support_tickets(
    pagination: PaginationParams = Depends(get_pagination),
    support_service: SupportServiceInterface = Depends(get_support_service),
    current_user: User = Depends(get_current_user),
):
    return support_service.list_my_tickets(
        current_user.id,
        skip=pagination.skip,
        limit=pagination.limit,
    )
