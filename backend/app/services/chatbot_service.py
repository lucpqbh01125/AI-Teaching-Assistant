"""AI Teaching Assistant Chatbot business logic with owner isolation, Document RAG, and LLMProvider."""

import logging
import re
from typing import Any, Dict, List, Tuple

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.message import Message
from repositories.interfaces.document_repository_interface import DocumentRepositoryInterface
from repositories.interfaces.event_repository_interface import EventRepositoryInterface
from repositories.interfaces.message_repository_interface import MessageRepositoryInterface
from schemas.chatbot import ChatHistoryResponse, ChatMessageResponse, ChatReplyResponse
from schemas.message import MessageCreate
from services.interfaces.chatbot_service_interface import ChatbotServiceInterface
from services.llm_provider import LLMProvider, llm_provider
from utils.datetime_utils import utc_now

logger = logging.getLogger(__name__)

CHAT_ROLE_USER = "user"
CHAT_ROLE_AI = "ai"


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


def _extract_relevant_excerpt(text: str, query: str, max_chars: int = 1200) -> str:
    """Select the most relevant excerpt from extracted document text using keyword overlap."""
    if not text:
        return ""
    tokens = [t for t in re.findall(r"\w+", query.lower()) if len(t) >= 3]
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    if not tokens or not paragraphs:
        return text[:max_chars]

    scored = []
    for idx, para in enumerate(paragraphs):
        lower = para.lower()
        score = sum(1 for tok in tokens if tok in lower)
        scored.append((score, idx, para))

    scored.sort(key=lambda item: (-item[0], item[1]))
    chosen = [p for score, _, p in scored if score > 0][:6]
    if not chosen:
        return text[:max_chars]

    joined = "\n".join(chosen)
    return joined[:max_chars]


class ChatbotService(ChatbotServiceInterface):
    def __init__(
        self,
        message_repo: MessageRepositoryInterface,
        document_repo: DocumentRepositoryInterface,
        event_repo: EventRepositoryInterface,
        provider: LLMProvider = llm_provider,
    ) -> None:
        self._message_repo = message_repo
        self._document_repo = document_repo
        self._event_repo = event_repo
        self._provider = provider

    def get_history(
        self,
        user_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> ChatHistoryResponse:
        thread_id = _thread_id_for_user(user_id)
        total = self._message_repo.count_by_thread(thread_id, owner_id=user_id)
        raw_messages = self._message_repo.list_by_thread(
            thread_id, owner_id=user_id, skip=skip, limit=limit
        )
        ordered = list(reversed(raw_messages))
        return ChatHistoryResponse(
            thread_id=thread_id,
            total=total,
            items=[_to_chat_message(msg) for msg in ordered],
        )

    def _build_rag_context(
        self, user_id: int, content: str, user_name: str
    ) -> Tuple[str, List[str]]:
        """Gather user's processed documents and upcoming schedule for grounded AI responses."""
        sources: List[str] = []
        sections = [
            "You are an intelligent, concise Academic Teaching Assistant helping a lecturer.",
            "Respond in the same language as the user (Vietnamese or English) using clean Markdown.",
        ]
        if user_name:
            sections.append(f"Lecturer name: {user_name}.")

        upcoming = self._event_repo.list_upcoming(user_id, utc_now(), limit=5)
        if upcoming:
            ev_lines = [
                f"- {ev.title} | {ev.start_time.strftime('%Y-%m-%d %H:%M UTC')}"
                + (f" | {ev.location}" if ev.location else "")
                for ev in upcoming
            ]
            sections.append("Upcoming schedule:\n" + "\n".join(ev_lines))

        ready_docs = self._document_repo.list_ready_with_text(user_id, limit=5)
        if ready_docs:
            doc_blocks = []
            for doc in ready_docs:
                name = doc.original_name or doc.filename
                excerpt = _extract_relevant_excerpt(doc.extracted_text or "", content, max_chars=900)
                if excerpt:
                    sources.append(name)
                    doc_blocks.append(f"### Document: {name}\n{excerpt}")
            if doc_blocks:
                sections.append(
                    "Relevant excerpts from the lecturer's processed documents:\n"
                    + "\n\n".join(doc_blocks)
                )

        return "\n\n".join(sections), sources

    def _build_contextual_fallback_reply(
        self,
        user_id: int,
        content: str,
        user_name: str,
        sources: List[str],
    ) -> str:
        lower = content.lower()
        greeting_name = f" **{user_name}**" if user_name else ""

        if any(kw in lower for kw in ("lịch", "calendar", "event", "sự kiện", "hôm nay", "sắp tới")):
            upcoming = self._event_repo.list_upcoming(user_id, utc_now(), limit=5)
            if not upcoming:
                return (
                    "Hiện tại bạn **chưa có sự kiện sắp tới** nào trong lịch.\n\n"
                    "Bạn có thể mở mục **Calendar** để thêm lịch giảng dạy hoặc đặt nhắc nhở mới."
                )
            lines = [
                f"- **{ev.title}** — `{ev.start_time.strftime('%d/%m/%Y %H:%M UTC')}`"
                + (f" ({ev.location})" if ev.location else "")
                for ev in upcoming
            ]
            return "### Các sự kiện sắp tới của bạn\n" + "\n".join(lines)

        if any(kw in lower for kw in ("tài liệu", "document", "file", "pdf", "docx", "pptx", "slide")):
            total_docs = self._document_repo.count_by_owner(user_id, folder_id="all")
            recent_docs = self._document_repo.list_by_owner(
                user_id, skip=0, limit=5, folder_id="all"
            )
            if total_docs == 0:
                return (
                    "Bạn chưa tải lên tài liệu nào.\n\n"
                    "Hãy vào mục **Documents** để tải lên tệp PDF, DOCX, PPTX hoặc TXT và bấm **Process** để AI đọc nội dung."
                )
            lines = [
                f"- **{doc.original_name or doc.filename}** (`{doc.status}`)"
                for doc in recent_docs
            ]
            return (
                f"Bạn hiện có **{total_docs} tài liệu**. Danh sách gần đây:\n"
                + "\n".join(lines)
            )

        # If processed documents have matching excerpts, quote the matched snippet directly!
        ready_docs = self._document_repo.list_ready_with_text(user_id, limit=5)
        for doc in ready_docs:
            excerpt = _extract_relevant_excerpt(doc.extracted_text or "", content, max_chars=400)
            tokens = [t for t in re.findall(r"\w+", lower) if len(t) >= 3]
            if excerpt and tokens and any(t in excerpt.lower() for t in tokens):
                name = doc.original_name or doc.filename
                return (
                    f"Tìm thấy nội dung liên quan trong tài liệu **{name}**:\n\n"
                    f"> {excerpt}\n\n"
                    "*Cấu hình `GEMINI_API_KEY` hoặc `OPENAI_API_KEY` trong `.env` để bật phân tích AI chuyên sâu.*"
                )

        if any(kw in lower for kw in ("xin chào", "hello", "hi", "chào", "help", "giúp")):
            return (
                f"Xin chào{greeting_name}! Tôi là **AI Teaching Assistant**.\n\n"
                "Tôi có thể giúp bạn:\n"
                "- **Tra cứu & tóm tắt** tài liệu học thuật đã xử lý\n"
                "- **Kiểm tra lịch giảng dạy** và sự kiện sắp tới\n"
                "- **Soạn thảo** thông báo / bài giảng nhanh"
            )

        return (
            f"Tôi đã ghi nhận câu hỏi: *\"{content}\"*.\n\n"
            "Hiện chưa có khóa LLM (`GEMINI_API_KEY` / `OPENAI_API_KEY`) được cấu hình trong máy chủ, "
            "nên tôi đang chạy ở chế độ tra cứu cục bộ. Bạn có thể hỏi về **lịch sắp tới** hoặc **tài liệu của tôi**."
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
            MessageCreate(threadId=thread_id, content=content, dName=CHAT_ROLE_USER),
            owner_id=user_id,
        )

        system_prompt, sources = self._build_rag_context(user_id, content, user_name)
        history_payload = [{"role": m.role, "content": m.content} for m in prior_history]

        reply_text = await self._provider.generate_reply(
            system_prompt=system_prompt,
            user_message=content,
            history=history_payload,
            user_id=user_id,
        )
        if not reply_text:
            reply_text = self._build_contextual_fallback_reply(
                user_id, content, user_name, sources
            )

        saved_ai_msg = self._message_repo.create_message(
            MessageCreate(threadId=thread_id, content=reply_text, dName=CHAT_ROLE_AI),
            owner_id=user_id,
        )

        return ChatReplyResponse(
            thread_id=thread_id,
            user_message=_to_chat_message(saved_user_msg),
            assistant_message=_to_chat_message(saved_ai_msg),
            sources=sources,
        )

    def clear_history(self, user_id: int) -> Dict[str, Any]:
        thread_id = _thread_id_for_user(user_id)
        deleted = self._message_repo.delete_by_thread(thread_id, owner_id=user_id)
        return {
            "thread_id": thread_id,
            "deleted_count": deleted,
            "message": "Chat history cleared successfully",
        }
