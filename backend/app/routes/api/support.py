"""Support ticket routes powering the Help Center contact form."""

from fastapi import APIRouter, Depends, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from dependencies.deps import PaginationParams, get_current_user, get_db, get_pagination
from models.support_ticket import SupportTicket
from models.user import User
from schemas.support import (
    SupportTicketCreate,
    SupportTicketListResponse,
    SupportTicketResponse,
)

router = APIRouter()


@router.post(
    "/tickets",
    response_model=SupportTicketResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_support_ticket(
    payload: SupportTicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = SupportTicket(
        user_id=current_user.id,
        subject=payload.subject.strip(),
        category=payload.category.strip().lower(),
        message=payload.message.strip(),
        status="open",
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("/tickets", response_model=SupportTicketListResponse)
def list_support_tickets(
    pagination: PaginationParams = Depends(get_pagination),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(SupportTicket).filter(SupportTicket.user_id == current_user.id)
    total = query.count()
    items = (
        query.order_by(desc(SupportTicket.created_at), desc(SupportTicket.id))
        .offset(pagination.skip)
        .limit(pagination.limit)
        .all()
    )
    return SupportTicketListResponse(
        total=total,
        items=[SupportTicketResponse.model_validate(item) for item in items],
    )
