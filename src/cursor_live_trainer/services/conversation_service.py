"""Conversation management service."""

from cursor_live_trainer.config import Settings
from cursor_live_trainer.repositories import ConversationRepository
from cursor_live_trainer.schemas import ConversationDetail, ConversationSummary, MessageResponse


class ConversationService:
    """Manage chat conversations and history."""

    def __init__(self, repository: ConversationRepository, settings: Settings) -> None:
        self._repository = repository
        self._settings = settings

    async def create_conversation(self, title: str = "New Conversation") -> ConversationSummary:
        return await self._repository.create(title=title)

    async def get_conversation(self, conversation_id: str) -> ConversationDetail | None:
        return await self._repository.get_by_id(conversation_id)

    async def list_conversations(self) -> list[ConversationSummary]:
        return await self._repository.list_all()

    async def add_user_message(self, conversation_id: str, content: str) -> MessageResponse:
        return await self._repository.add_message(conversation_id, "user", content)

    async def add_assistant_message(
        self,
        conversation_id: str,
        content: str,
        sources_json: str | None = None,
        confidence: float | None = None,
    ) -> MessageResponse:
        return await self._repository.add_message(
            conversation_id,
            "assistant",
            content,
            sources_json=sources_json,
            confidence=confidence,
        )

    async def delete_conversation(self, conversation_id: str) -> bool:
        return await self._repository.delete(conversation_id)

    async def clear_all_conversations(self) -> int:
        return await self._repository.delete_all()

    async def build_history_context(self, conversation_id: str) -> str:
        """Build recent conversation history for RAG context."""
        conversation = await self._repository.get_by_id(conversation_id)
        if not conversation:
            return ""
        recent = conversation.messages[-self._settings.max_conversation_history :]
        lines = [f"{m.role}: {m.content}" for m in recent]
        return "\n".join(lines)

    async def update_title_from_message(self, conversation_id: str, message: str) -> None:
        conversation = await self._repository.get_by_id(conversation_id)
        if conversation and conversation.title == "New Conversation":
            title = message[:60] + ("..." if len(message) > 60 else "")
            await self._repository.update_title(conversation_id, title)
