"""Support ticket service implementation."""

from core.constants import (
    DEFAULT_LIMIT,
    DEFAULT_SKIP,
    SUPPORT_DEFAULT_CATEGORY,
    SUPPORT_DEFAULT_STATUS,
)
from repositories.interfaces.support_ticket_repository_interface import (
    SupportTicketRepositoryInterface,
)
from schemas.support import (
    SupportTicketCreate,
    SupportTicketListResponse,
    SupportTicketResponse,
)
from services.interfaces.support_service_interface import SupportServiceInterface


class SupportService(SupportServiceInterface):
    def __init__(self, support_repo: SupportTicketRepositoryInterface) -> None:
        self.support_repo = support_repo

    def create_ticket(
        self, user_id: int, payload: SupportTicketCreate
    ) -> SupportTicketResponse:
        ticket = self.support_repo.create_ticket(
            user_id=user_id,
            subject=payload.subject.strip(),
            category=(payload.category or SUPPORT_DEFAULT_CATEGORY).strip() or SUPPORT_DEFAULT_CATEGORY,
            message=payload.message.strip(),
            status=SUPPORT_DEFAULT_STATUS,
        )
        return SupportTicketResponse.model_validate(ticket)

    def list_my_tickets(
        self, user_id: int, *, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> SupportTicketListResponse:
        total = self.support_repo.count_by_user(user_id)
        items = self.support_repo.list_by_user(user_id, skip=skip, limit=limit)
        return SupportTicketListResponse(
            total=total,
            items=[SupportTicketResponse.model_validate(item) for item in items],
        )
