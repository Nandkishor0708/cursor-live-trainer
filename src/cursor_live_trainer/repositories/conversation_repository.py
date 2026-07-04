"""Conversation repository implementation."""

import json

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from cursor_live_trainer.models import ConversationORM, MessageORM
from cursor_live_trainer.schemas import (
    ConversationDetail,
    ConversationSummary,
    MessageResponse,
    SourceCitation,
)


class ConversationRepository:
    """SQLite-backed conversation repository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, title: str = "New Conversation") -> ConversationSummary:
        conversation = ConversationORM(title=title)
        self._session.add(conversation)
        await self._session.commit()
        await self._session.refresh(conversation)
        return self._to_summary(conversation, 0)

    async def get_by_id(self, conversation_id: str) -> ConversationDetail | None:
        result = await self._session.execute(
            select(ConversationORM)
            .options(selectinload(ConversationORM.messages))
            .where(ConversationORM.id == conversation_id)
        )
        conversation = result.scalar_one_or_none()
        if not conversation:
            return None
        return ConversationDetail(
            id=conversation.id,
            title=conversation.title,
            messages=[self._to_message_response(m) for m in conversation.messages],
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
        )

    async def list_all(self) -> list[ConversationSummary]:
        result = await self._session.execute(
            select(
                ConversationORM,
                func.count(MessageORM.id).label("message_count"),
            )
            .outerjoin(MessageORM, MessageORM.conversation_id == ConversationORM.id)
            .group_by(ConversationORM.id)
            .order_by(ConversationORM.updated_at.desc())
        )
        summaries: list[ConversationSummary] = []
        for row in result.all():
            conversation, message_count = row
            summaries.append(self._to_summary(conversation, int(message_count)))
        return summaries

    async def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        sources_json: str | None = None,
        confidence: float | None = None,
    ) -> MessageResponse:
        message = MessageORM(
            conversation_id=conversation_id,
            role=role,
            content=content,
            sources_json=sources_json,
            confidence=confidence,
        )
        self._session.add(message)
        await self._session.execute(
            update(ConversationORM)
            .where(ConversationORM.id == conversation_id)
            .values(updated_at=func.now())
        )
        await self._session.commit()
        await self._session.refresh(message)
        return self._to_message_response(message)

    async def delete(self, conversation_id: str) -> bool:
        result = await self._session.execute(
            delete(ConversationORM).where(ConversationORM.id == conversation_id)
        )
        await self._session.commit()
        return result.rowcount > 0

    async def delete_all(self) -> int:
        result = await self._session.execute(delete(ConversationORM))
        await self._session.commit()
        return result.rowcount

    async def update_title(self, conversation_id: str, title: str) -> None:
        await self._session.execute(
            update(ConversationORM).where(ConversationORM.id == conversation_id).values(title=title)
        )
        await self._session.commit()

    @staticmethod
    def _to_summary(conversation: ConversationORM, message_count: int) -> ConversationSummary:
        return ConversationSummary(
            id=conversation.id,
            title=conversation.title,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            message_count=message_count,
        )

    @staticmethod
    def _to_message_response(message: MessageORM) -> MessageResponse:
        sources: list[SourceCitation] = []
        if message.sources_json:
            try:
                raw_sources = json.loads(message.sources_json)
                sources = [SourceCitation(**s) for s in raw_sources]
            except (json.JSONDecodeError, TypeError, ValueError):
                sources = []
        return MessageResponse(
            id=message.id,
            role=message.role,
            content=message.content,
            sources=sources,
            confidence=message.confidence,
            created_at=message.created_at,
        )
