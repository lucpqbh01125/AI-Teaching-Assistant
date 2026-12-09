"""Support ticket service contract."""

from abc import ABC, abstractmethod

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from schemas.support import (
    SupportTicketCreate,
    SupportTicketListResponse,
    SupportTicketResponse,
)


class SupportServiceInterface(ABC):
    @abstractmethod
    def create_ticket(
        self, user_id: int, payload: SupportTicketCreate
    ) -> SupportTicketResponse:
        raise NotImplementedError

    @abstractmethod
    def list_my_tickets(
        self, user_id: int, *, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> SupportTicketListResponse:
        raise NotImplementedError
