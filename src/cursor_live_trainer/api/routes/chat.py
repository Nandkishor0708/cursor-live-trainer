"""Chat API routes."""

import json

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from cursor_live_trainer.api.deps import get_chat_service, get_conversation_service
from cursor_live_trainer.schemas import ChatRequest, ChatResponse, ConversationSummary, DeleteResponse
from cursor_live_trainer.services import ChatService, ConversationService

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/conversations", response_model=ConversationSummary)
async def create_conversation(
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> ConversationSummary:
    """Create a new empty conversation."""
    return await conversation_service.create_conversation()


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service),
) -> ChatResponse | StreamingResponse:
    if request.stream:
        return StreamingResponse(
            _stream_events(chat_service, request.message, request.conversation_id),
            media_type="text/event-stream",
        )
    return await chat_service.chat(request.message, request.conversation_id)


async def _stream_events(
    chat_service: ChatService,
    message: str,
    conversation_id: str | None,
):
    async for event in chat_service.chat_stream(message, conversation_id):
        yield f"event: {event.event}\ndata: {json.dumps(event.data)}\n\n"


@router.get("/history", response_model=list)
async def get_chat_history(
    conversation_id: str | None = Query(default=None),
    conversation_service: ConversationService = Depends(get_conversation_service),
):
    if conversation_id:
        detail = await conversation_service.get_conversation(conversation_id)
        return detail.messages if detail else []
    return await conversation_service.list_conversations()


@router.delete("/history", response_model=DeleteResponse)
async def clear_chat_history(
    conversation_id: str | None = Query(default=None),
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> DeleteResponse:
    if conversation_id:
        deleted = await conversation_service.delete_conversation(conversation_id)
        return DeleteResponse(
            success=deleted,
            message="Conversation deleted" if deleted else "Conversation not found",
        )
    count = await conversation_service.clear_all_conversations()
    return DeleteResponse(success=True, message=f"Cleared {count} conversations")
