"""Chat service with RAG and streaming."""

import json
from collections.abc import AsyncIterator
from dataclasses import dataclass, field

from cursor_live_trainer.rag import RAGChain
from cursor_live_trainer.repositories import MetricsRepository
from cursor_live_trainer.schemas import ChatResponse, SourceCitation
from cursor_live_trainer.services.conversation_service import ConversationService
from cursor_live_trainer.services.retrieval_service import RetrievalService
from cursor_live_trainer.utils import sanitize_text


@dataclass
class StreamEvent:
    """SSE stream event payload."""

    event: str
    data: dict = field(default_factory=dict)


class ChatService:
    """Orchestrate RAG-based chat with conversation memory."""

    def __init__(
        self,
        conversation_service: ConversationService,
        retrieval_service: RetrievalService,
        rag_chain: RAGChain,
        metrics_repository: MetricsRepository,
    ) -> None:
        self._conversation = conversation_service
        self._retrieval = retrieval_service
        self._rag = rag_chain
        self._metrics = metrics_repository

    async def chat(self, message: str, conversation_id: str | None = None) -> ChatResponse:
        """Process a non-streaming chat message."""
        question = sanitize_text(message)
        conv_id = await self._resolve_conversation(conversation_id)
        await self._conversation.add_user_message(conv_id, question)
        await self._conversation.update_title_from_message(conv_id, question)

        history = await self._conversation.build_history_context(conv_id)
        sources = await self._retrieval.retrieve(question)
        filtered = self._rag.filter_sources(sources, question)

        answer, confidence = await self._rag.generate_answer(question, sources, history)
        follow_ups = await self._rag.generate_follow_ups(question, answer)

        sources_json = json.dumps([s.model_dump() for s in filtered])
        await self._conversation.add_assistant_message(
            conv_id, answer, sources_json=sources_json, confidence=confidence
        )
        await self._metrics.increment("total_chats")

        return ChatResponse(
            conversation_id=conv_id,
            message=answer,
            sources=filtered,
            confidence=confidence,
            follow_up_questions=follow_ups,
        )

    async def chat_stream(
        self,
        message: str,
        conversation_id: str | None = None,
    ) -> AsyncIterator[StreamEvent]:
        """Process a streaming chat message."""
        question = sanitize_text(message)
        conv_id = await self._resolve_conversation(conversation_id)

        yield StreamEvent("conversation_id", {"conversation_id": conv_id})

        await self._conversation.add_user_message(conv_id, question)
        await self._conversation.update_title_from_message(conv_id, question)

        history = await self._conversation.build_history_context(conv_id)
        sources = await self._retrieval.retrieve(question)
        filtered = self._rag.filter_sources(sources, question)
        confidence = self._rag.compute_confidence(filtered)

        yield StreamEvent("sources", {"sources": [s.model_dump() for s in filtered]})
        if confidence is not None:
            yield StreamEvent("confidence", {"confidence": confidence})

        full_answer = ""
        async for token in self._rag.stream_answer(question, sources, history):
            full_answer += token
            yield StreamEvent("token", {"token": token})

        follow_ups = await self._rag.generate_follow_ups(question, full_answer)
        sources_json = json.dumps([s.model_dump() for s in filtered])
        await self._conversation.add_assistant_message(
            conv_id, full_answer, sources_json=sources_json, confidence=confidence
        )
        await self._metrics.increment("total_chats")

        yield StreamEvent("follow_ups", {"questions": follow_ups})
        yield StreamEvent("done", {"conversation_id": conv_id})

    async def _resolve_conversation(self, conversation_id: str | None) -> str:
        if conversation_id:
            conversation = await self._conversation.get_conversation(conversation_id)
            if conversation:
                return conversation_id
        new_conv = await self._conversation.create_conversation()
        return new_conv.id
