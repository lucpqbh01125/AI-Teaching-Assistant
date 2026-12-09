"""SupportTicket repository contract."""

from abc import abstractmethod
from typing import List

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.support_ticket import SupportTicket
from repositories.interfaces.base_repository_interface import BaseRepositoryInterface


class SupportTicketRepositoryInterface(BaseRepositoryInterface[SupportTicket]):
    @abstractmethod
    def create_ticket(
        self,
        *,
        user_id: int,
        subject: str,
        category: str,
        message: str,
        status: str,
    ) -> SupportTicket:
        raise NotImplementedError

    @abstractmethod
    def list_by_user(
        self, user_id: int, *, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[SupportTicket]:
        raise NotImplementedError

    @abstractmethod
    def count_by_user(self, user_id: int) -> int:
        raise NotImplementedError
