"""AI Teaching Assistant Chatbot routes delegating to ChatbotServiceInterface."""

from fastapi import APIRouter, Depends

from dependencies.deps import (
    AuthenticatedUserSnapshot,
    PaginationParams,
    get_current_user,
    get_current_user_detached,
    get_pagination,
)
from dependencies.services import get_chatbot_service, get_chatbot_service_detached
from models.user import User
from schemas.chatbot import ChatHistoryResponse, ChatReplyResponse, ChatSendRequest
from services.interfaces import ChatbotServiceInterface

router = APIRouter()


@router.get("/history", response_model=ChatHistoryResponse)
def get_chat_history(
    pagination: PaginationParams = Depends(get_pagination),
    chatbot_service: ChatbotServiceInterface = Depends(get_chatbot_service),
    current_user: User = Depends(get_current_user),
):
    return chatbot_service.get_history(
        current_user.id, skip=pagination.skip, limit=pagination.limit
    )


@router.post("/messages", response_model=ChatReplyResponse)
async def send_chat_message(
    payload: ChatSendRequest,
    chatbot_service: ChatbotServiceInterface = Depends(get_chatbot_service_detached),
    current_user: AuthenticatedUserSnapshot = Depends(get_current_user_detached),
):
    return await chatbot_service.send_message(
        current_user.id, payload.content, user_name=current_user.name
    )


@router.delete("/history")
def clear_chat_history(
    chatbot_service: ChatbotServiceInterface = Depends(get_chatbot_service),
    current_user: User = Depends(get_current_user),
):
    return chatbot_service.clear_history(current_user.id)
