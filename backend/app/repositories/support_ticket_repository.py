"""SQLAlchemy implementation of SupportTicketRepositoryInterface."""

from typing import List

from sqlalchemy import desc
from sqlalchemy.orm import Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.support_ticket import SupportTicket
from repositories.base_repository import BaseRepository
from repositories.interfaces.support_ticket_repository_interface import (
    SupportTicketRepositoryInterface,
)


class SupportTicketRepository(BaseRepository[SupportTicket], SupportTicketRepositoryInterface):
    def __init__(self, db: Session) -> None:
        super().__init__(db, SupportTicket)

    def create_ticket(
        self,
        *,
        user_id: int,
        subject: str,
        category: str,
        message: str,
        status: str,
    ) -> SupportTicket:
        ticket = SupportTicket(
            user_id=user_id,
            subject=subject,
            category=category,
            message=message,
            status=status,
        )
        return self.add(ticket, commit=True)

    def list_by_user(
        self, user_id: int, *, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[SupportTicket]:
        return (
            self.db.query(SupportTicket)
            .filter(SupportTicket.user_id == user_id)
            .order_by(desc(SupportTicket.created_at), desc(SupportTicket.id))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_by_user(self, user_id: int) -> int:
        return (
            self.db.query(SupportTicket)
            .filter(SupportTicket.user_id == user_id)
            .count()
        )
