"""Chatbot service contract."""

from abc import ABC, abstractmethod
from typing import Any, Dict

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from schemas.chatbot import ChatHistoryResponse, ChatReplyResponse


class ChatbotServiceInterface(ABC):
    @abstractmethod
    def get_history(
        self,
        user_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> ChatHistoryResponse:
        raise NotImplementedError

    @abstractmethod
    async def send_message(
        self,
        user_id: int,
        content: str,
        user_name: str = "",
    ) -> ChatReplyResponse:
        raise NotImplementedError

    @abstractmethod
    def clear_history(self, user_id: int) -> Dict[str, Any]:
        raise NotImplementedError
