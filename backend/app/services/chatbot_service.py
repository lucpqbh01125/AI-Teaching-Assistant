"""AI Teaching Assistant Chatbot business logic (persisted thread + external AI / context-aware fallback)."""

import asyncio
import logging
from typing import Any, Dict, List, Optional

import aiohttp

from core.config import settings
from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.message import Message
from repositories.interfaces.document_repository_interface import DocumentRepositoryInterface
from repositories.interfaces.event_repository_interface import EventRepositoryInterface
from repositories.interfaces.message_repository_interface import MessageRepositoryInterface
from schemas.chatbot import ChatHistoryResponse, ChatMessageResponse, ChatReplyResponse
from schemas.message import MessageCreate
from services.interfaces.chatbot_service_interface import ChatbotServiceInterface
from utils.datetime_utils import utc_now

logger = logging.getLogger(__name__)

CHAT_ROLE_USER = "user"
CHAT_ROLE_AI = "ai"
AI_CHAT_TIMEOUT_SECONDS = 6


def _thread_id_for_user(user_id: int) -> str:
    return f"chatbot_user_{user_id}"


def _to_chat_message(msg: Message) -> ChatMessageResponse:
    role = CHAT_ROLE_AI if msg.dName == CHAT_ROLE_AI else CHAT_ROLE_USER
    return ChatMessageResponse(
        id=msg.id,
        role=role,
        content=msg.content,
        created_at=msg.created_at,
    )


class ChatbotService(ChatbotServiceInterface):
    def __init__(
        self,
        message_repo: MessageRepositoryInterface,
        document_repo: DocumentRepositoryInterface,
        event_repo: EventRepositoryInterface,
    ) -> None:
        self._message_repo = message_repo
        self._document_repo = document_repo
        self._event_repo = event_repo

    def get_history(
        self,
        user_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> ChatHistoryResponse:
        thread_id = _thread_id_for_user(user_id)
        total = self._message_repo.count_by_thread(thread_id)
        raw_messages = self._message_repo.list_by_thread(thread_id, skip=skip, limit=limit)
        # Return in chronological ascending order for chat UI display
        ordered = list(reversed(raw_messages))
        return ChatHistoryResponse(
            thread_id=thread_id,
            total=total,
            items=[_to_chat_message(msg) for msg in ordered],
        )

    async def _query_external_ai(
        self,
        user_id: int,
        content: str,
        history: List[ChatMessageResponse],
    ) -> Optional[str]:
        if not settings.AI_SERVICE_URL:
            return None

        endpoint = f"{settings.AI_SERVICE_URL.rstrip('/')}/chat"
        payload = {
            "user_id": user_id,
            "message": content,
            "history": [{"role": m.role, "content": m.content} for m in history[-8:]],
        }
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    endpoint,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=AI_CHAT_TIMEOUT_SECONDS),
                ) as response:
                    if response.status != 200:
                        return None
                    data = await response.json()
                    reply = (
                        data.get("reply")
                        or data.get("answer")
                        or data.get("output")
                        or data.get("message")
                    )
                    if isinstance(reply, str) and reply.strip():
                        return reply.strip()
                    return None
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
            return None

    def _build_contextual_fallback_reply(
        self,
        user_id: int,
        content: str,
        user_name: str,
    ) -> str:
        lower = content.lower()
        greeting_name = f" {user_name}" if user_name else ""

        if any(kw in lower for kw in ("lịch", "calendar", "event", "sự kiện", "hôm nay", "sắp tới")):
            upcoming = self._event_repo.list_upcoming(user_id, utc_now(), limit=5)
            if not upcoming:
                return (
                    f"Hiện tại bạn chưa có sự kiện sắp tới nào trong lịch. "
                    f"Bạn có thể vào mục Calendar để tạo sự kiện mới và đặt nhắc nhở nhé!"
                )
            lines = [
                f"• {ev.title} ({ev.start_time.strftime('%d/%m %H:%M')})"
                for ev in upcoming
            ]
            return "Các sự kiện sắp tới của bạn:\n" + "\n".join(lines)

        if any(kw in lower for kw in ("tài liệu", "document", "file", "pdf", "docx", "pptx", "slide")):
            total_docs = self._document_repo.count_by_owner(user_id, folder_id="all")
            recent_docs = self._document_repo.list_by_owner(
                user_id, skip=0, limit=5, folder_id="all"
            )
            if total_docs == 0:
                return (
                    "Bạn chưa tải lên tài liệu nào. Hãy vào mục Documents → New → New file "
                    "để tải lên PDF, DOCX hoặc PPTX nhé!"
                )
            lines = [f"• {doc.original_name or doc.filename}" for doc in recent_docs]
            return (
                f"Bạn hiện có {total_docs} tài liệu. Một số tài liệu gần đây:\n"
                + "\n".join(lines)
            )

        if any(kw in lower for kw in ("xin chào", "hello", "hi", "chào", "help", "giúp")):
            return (
                f"Xin chào{greeting_name}! Tôi là trợ lý học tập AI.\n"
                "Tôi có thể hỗ trợ bạn:\n"
                "• Tra cứu nhanh tài liệu đã tải lên\n"
                "• Xem các sự kiện & lịch học sắp tới\n"
                "• Hướng dẫn sử dụng các tính năng trên hệ thống"
            )

        return (
            f"Tôi đã ghi nhận câu hỏi của bạn: \"{content}\".\n"
            "Bạn có thể hỏi tôi về \"tài liệu của tôi\", \"lịch sắp tới\", hoặc kết nối "
            "AI_SERVICE_URL để mở khóa trả lời AI chuyên sâu theo tài liệu học tập."
        )

    async def send_message(
        self,
        user_id: int,
        content: str,
        user_name: str = "",
    ) -> ChatReplyResponse:
        thread_id = _thread_id_for_user(user_id)
        prior_history = self.get_history(user_id, skip=0, limit=10).items

        saved_user_msg = self._message_repo.create_message(
            MessageCreate(threadId=thread_id, content=content, dName=CHAT_ROLE_USER)
        )

        reply_text = await self._query_external_ai(user_id, content, prior_history)
        if not reply_text:
            reply_text = self._build_contextual_fallback_reply(user_id, content, user_name)

        saved_ai_msg = self._message_repo.create_message(
            MessageCreate(threadId=thread_id, content=reply_text, dName=CHAT_ROLE_AI)
        )

        return ChatReplyResponse(
            thread_id=thread_id,
            user_message=_to_chat_message(saved_user_msg),
            assistant_message=_to_chat_message(saved_ai_msg),
        )

    def clear_history(self, user_id: int) -> Dict[str, Any]:
        thread_id = _thread_id_for_user(user_id)
        deleted = self._message_repo.delete_by_thread(thread_id)
        return {
            "thread_id": thread_id,
            "deleted_count": deleted,
            "message": "Chat history cleared successfully",
        }
