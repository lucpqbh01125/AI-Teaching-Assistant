"""AI Teaching Assistant Chatbot business logic with owner isolation, Document RAG, and LLMProvider."""

import logging
import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

import anyio
from sqlalchemy.orm import Session

from core.constants import (
    CACHE_KEY_CHATBOT_USER_PREFIX,
    CHAT_HISTORY_CONTEXT_LIMIT,
    CHAT_RAG_DOC_LIMIT,
    CHAT_RAG_UPCOMING_LIMIT,
    CHAT_ROLE_AI,
    CHAT_ROLE_USER,
    DEFAULT_LIMIT,
    DEFAULT_SKIP,
)
from models.message import Message
from repositories.document_repository import DocumentRepository
from repositories.event_repository import EventRepository
from repositories.interfaces.document_repository_interface import DocumentRepositoryInterface
from repositories.interfaces.event_repository_interface import EventRepositoryInterface
from repositories.interfaces.message_repository_interface import MessageRepositoryInterface
from repositories.message_repository import MessageRepository
from schemas.chatbot import ChatHistoryResponse, ChatMessageResponse, ChatReplyResponse
from schemas.message import MessageCreate
from services.interfaces.chatbot_service_interface import ChatbotServiceInterface
from services.llm_provider import LLMProvider, llm_provider
from utils.datetime_utils import utc_now

logger = logging.getLogger(__name__)


def _thread_id_for_user(user_id: int) -> str:
    return f"{CACHE_KEY_CHATBOT_USER_PREFIX}{user_id}"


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


@dataclass(frozen=True)
class RagContext:
    """Detached RAG context snapshot passed cleanly across sync DB -> async LLM boundaries."""

    system_prompt: str
    sources: List[str]
    upcoming: List[Dict[str, Any]]
    ready_docs: List[Dict[str, str]]
    total_docs: int
    recent_docs: List[Dict[str, str]]


@dataclass(frozen=True)
class PreparedChatTurn:
    """Immutable turn state persisted before invoking the external LLM provider."""

    thread_id: str
    user_message: ChatMessageResponse
    history_payload: List[Dict[str, str]]
    rag: RagContext


class ChatbotService(ChatbotServiceInterface):
    def __init__(
        self,
        message_repo: Optional[MessageRepositoryInterface],
        document_repo: Optional[DocumentRepositoryInterface],
        event_repo: Optional[EventRepositoryInterface],
        provider: LLMProvider = llm_provider,
        session_factory: Optional[Callable[[], Session]] = None,
    ) -> None:
        self._message_repo = message_repo
        self._document_repo = document_repo
        self._event_repo = event_repo
        self._provider = provider
        self._session_factory = session_factory

    def get_history(
        self,
        user_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> ChatHistoryResponse:
        thread_id = _thread_id_for_user(user_id)
        if self._message_repo is None and self._session_factory is not None:
            db = self._session_factory()
            try:
                message_repo: MessageRepositoryInterface = MessageRepository(db)
                total = message_repo.count_by_thread(thread_id, owner_id=user_id)
                raw_messages = message_repo.list_by_thread(
                    thread_id, owner_id=user_id, skip=skip, limit=limit
                )
                ordered = list(reversed(raw_messages))
                return ChatHistoryResponse(
                    thread_id=thread_id,
                    total=total,
                    items=[_to_chat_message(msg) for msg in ordered],
                )
            finally:
                db.close()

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
        self,
        user_id: int,
        content: str,
        user_name: str,
        *,
        event_repo: Optional[EventRepositoryInterface] = None,
        document_repo: Optional[DocumentRepositoryInterface] = None,
    ) -> RagContext:
        """Gather user's processed documents and upcoming schedule as detached snapshots."""
        active_event_repo = event_repo or self._event_repo
        active_doc_repo = document_repo or self._document_repo

        sources: List[str] = []
        sections = [
            "You are an intelligent, concise Academic Teaching Assistant helping a lecturer.",
            "Respond in the same language as the user (Vietnamese or English) using clean Markdown.",
        ]
        if user_name:
            sections.append(f"Lecturer name: {user_name}.")

        upcoming = active_event_repo.list_upcoming(
            user_id, utc_now(), limit=CHAT_RAG_UPCOMING_LIMIT
        )
        upcoming_snapshots: List[Dict[str, Any]] = []
        if upcoming:
            ev_lines = []
            for ev in upcoming:
                upcoming_snapshots.append(
                    {
                        "title": ev.title,
                        "start_time": ev.start_time,
                        "location": ev.location,
                    }
                )
                ev_lines.append(
                    f"- {ev.title} | {ev.start_time.strftime('%Y-%m-%d %H:%M UTC')}"
                    + (f" | {ev.location}" if ev.location else "")
                )
            sections.append("Upcoming schedule:\n" + "\n".join(ev_lines))

        ready_docs = active_doc_repo.list_ready_with_text(
            user_id, limit=CHAT_RAG_DOC_LIMIT
        )
        ready_doc_snapshots: List[Dict[str, str]] = []
        if ready_docs:
            doc_blocks = []
            for doc in ready_docs:
                name = doc.original_name or doc.filename
                extracted = doc.extracted_text or ""
                ready_doc_snapshots.append({"name": name, "extracted_text": extracted})
                excerpt = _extract_relevant_excerpt(extracted, content, max_chars=900)
                if excerpt:
                    sources.append(name)
                    doc_blocks.append(f"### Document: {name}\n{excerpt}")
            if doc_blocks:
                sections.append(
                    "Relevant excerpts from the lecturer's processed documents:\n"
                    + "\n\n".join(doc_blocks)
                )

        total_docs = active_doc_repo.count_by_owner(user_id, folder_id="all")
        recent_docs_raw = (
            active_doc_repo.list_by_owner(user_id, skip=0, limit=5, folder_id="all")
            if total_docs > 0
            else []
        )
        recent_doc_snapshots = [
            {
                "name": doc.original_name or doc.filename,
                "status": str(doc.status),
            }
            for doc in recent_docs_raw
        ]

        return RagContext(
            system_prompt="\n\n".join(sections),
            sources=sources,
            upcoming=upcoming_snapshots,
            ready_docs=ready_doc_snapshots,
            total_docs=total_docs,
            recent_docs=recent_doc_snapshots,
        )

    def _build_contextual_fallback_reply(
        self,
        content: str,
        user_name: str,
        upcoming: List[Dict[str, Any]],
        ready_docs: List[Dict[str, str]],
        total_docs: int,
        recent_docs: List[Dict[str, str]],
    ) -> str:
        lower = content.lower()
        greeting_name = f" **{user_name}**" if user_name else ""

        if any(kw in lower for kw in ("lịch", "calendar", "event", "sự kiện", "hôm nay", "sắp tới")):
            if not upcoming:
                return (
                    "Hiện tại bạn **chưa có sự kiện sắp tới** nào trong lịch.\n\n"
                    "Bạn có thể mở mục **Calendar** để thêm lịch giảng dạy hoặc đặt nhắc nhở mới."
                )
            lines = [
                f"- **{ev['title']}** — `{ev['start_time'].strftime('%d/%m/%Y %H:%M UTC')}`"
                + (f" ({ev['location']})" if ev.get("location") else "")
                for ev in upcoming
            ]
            return "### Các sự kiện sắp tới của bạn\n" + "\n".join(lines)

        if any(kw in lower for kw in ("tài liệu", "document", "file", "pdf", "docx", "pptx", "slide")):
            if total_docs == 0:
                return (
                    "Bạn chưa tải lên tài liệu nào.\n\n"
                    "Hãy vào mục **Documents** để tải lên tệp PDF, DOCX, PPTX hoặc TXT và bấm **Process** để AI đọc nội dung."
                )
            lines = [
                f"- **{doc['name']}** (`{doc['status']}`)"
                for doc in recent_docs
            ]
            return (
                f"Bạn hiện có **{total_docs} tài liệu**. Danh sách gần đây:\n"
                + "\n".join(lines)
            )

        # Hoist token extraction outside loop and reuse detached snapshots
        tokens = [t for t in re.findall(r"\w+", lower) if len(t) >= 3]
        if tokens:
            for doc in ready_docs:
                excerpt = _extract_relevant_excerpt(doc["extracted_text"], content, max_chars=400)
                if excerpt and any(t in excerpt.lower() for t in tokens):
                    name = doc["name"]
                    return (
                        f"Tìm thấy nội dung liên quan trong tài liệu **{name}**:\n\n"
                        f"> {excerpt}\n\n"
                        "*Trợ lý AI hiện đang chạy ở chế độ tra cứu cục bộ. Vui lòng thử lại sau hoặc liên hệ quản trị viên để bật phân tích AI nâng cao.*"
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
            "Dịch vụ AI nâng cao hiện tạm thời không khả dụng nên tôi đang chạy ở chế độ tra cứu cục bộ. "
            "Bạn có thể hỏi về **lịch sắp tới** hoặc **tài liệu của tôi**."
        )

    def _prepare_message_and_context(
        self, user_id: int, content: str, user_name: str
    ) -> PreparedChatTurn:
        if self._session_factory is not None:
            db = self._session_factory()
            try:
                msg_repo: MessageRepositoryInterface = MessageRepository(db)
                doc_repo: DocumentRepositoryInterface = DocumentRepository(db)
                ev_repo: EventRepositoryInterface = EventRepository(db)
                return self._prepare_with_repos(
                    user_id, content, user_name, msg_repo, doc_repo, ev_repo
                )
            except Exception:
                db.rollback()
                raise
            finally:
                db.close()

        return self._prepare_with_repos(
            user_id,
            content,
            user_name,
            self._message_repo,
            self._document_repo,
            self._event_repo,
        )

    def _prepare_with_repos(
        self,
        user_id: int,
        content: str,
        user_name: str,
        message_repo: MessageRepositoryInterface,
        document_repo: DocumentRepositoryInterface,
        event_repo: EventRepositoryInterface,
    ) -> PreparedChatTurn:
        thread_id = _thread_id_for_user(user_id)
        raw_prior = message_repo.list_by_thread(
            thread_id, owner_id=user_id, skip=0, limit=CHAT_HISTORY_CONTEXT_LIMIT
        )
        prior_history = [_to_chat_message(msg) for msg in reversed(raw_prior)]

        saved_user_msg = message_repo.create_message(
            MessageCreate(threadId=thread_id, content=content, dName=CHAT_ROLE_USER),
            owner_id=user_id,
        )
        user_msg_dto = _to_chat_message(saved_user_msg)

        rag = self._build_rag_context(
            user_id,
            content,
            user_name,
            event_repo=event_repo,
            document_repo=document_repo,
        )
        history_payload = [{"role": m.role, "content": m.content} for m in prior_history]
        return PreparedChatTurn(
            thread_id=thread_id,
            user_message=user_msg_dto,
            history_payload=history_payload,
            rag=rag,
        )

    def _persist_assistant_message(
        self, thread_id: str, reply_text: str, user_id: int
    ) -> ChatMessageResponse:
        if self._session_factory is not None:
            db = self._session_factory()
            try:
                msg_repo: MessageRepositoryInterface = MessageRepository(db)
                saved_ai_msg = msg_repo.create_message(
                    MessageCreate(threadId=thread_id, content=reply_text, dName=CHAT_ROLE_AI),
                    owner_id=user_id,
                )
                return _to_chat_message(saved_ai_msg)
            except Exception:
                db.rollback()
                raise
            finally:
                db.close()

        saved_ai_msg = self._message_repo.create_message(
            MessageCreate(threadId=thread_id, content=reply_text, dName=CHAT_ROLE_AI),
            owner_id=user_id,
        )
        return _to_chat_message(saved_ai_msg)

    async def send_message(
        self,
        user_id: int,
        content: str,
        user_name: str = "",
    ) -> ChatReplyResponse:
        turn = await anyio.to_thread.run_sync(
            self._prepare_message_and_context, user_id, content, user_name
        )

        reply_text = await self._provider.generate_reply(
            system_prompt=turn.rag.system_prompt,
            user_message=content,
            history=turn.history_payload,
            user_id=user_id,
        )
        if not reply_text:
            reply_text = await anyio.to_thread.run_sync(
                self._build_contextual_fallback_reply,
                content,
                user_name,
                turn.rag.upcoming,
                turn.rag.ready_docs,
                turn.rag.total_docs,
                turn.rag.recent_docs,
            )

        assistant_msg_dto = await anyio.to_thread.run_sync(
            self._persist_assistant_message, turn.thread_id, reply_text, user_id
        )

        return ChatReplyResponse(
            thread_id=turn.thread_id,
            user_message=turn.user_message,
            assistant_message=assistant_msg_dto,
            sources=turn.rag.sources,
        )

    def clear_history(self, user_id: int) -> Dict[str, Any]:
        thread_id = _thread_id_for_user(user_id)
        if self._message_repo is None and self._session_factory is not None:
            db = self._session_factory()
            try:
                message_repo: MessageRepositoryInterface = MessageRepository(db)
                deleted = message_repo.delete_by_thread(thread_id, owner_id=user_id)
            except Exception:
                db.rollback()
                raise
            finally:
                db.close()
        else:
            deleted = self._message_repo.delete_by_thread(thread_id, owner_id=user_id)
        return {
            "thread_id": thread_id,
            "deleted_count": deleted,
            "message": "Chat history cleared successfully",
        }
