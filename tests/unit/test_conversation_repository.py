"""Unit tests for conversation repository."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from cursor_live_trainer.repositories.conversation_repository import ConversationRepository


@pytest.mark.asyncio
async def test_create_conversation(db_session: AsyncSession) -> None:
    repo = ConversationRepository(db_session)
    conv = await repo.create("Test Chat")
    assert conv.id
    assert conv.title == "Test Chat"


@pytest.mark.asyncio
async def test_add_and_get_messages(db_session: AsyncSession) -> None:
    repo = ConversationRepository(db_session)
    conv = await repo.create()
    await repo.add_message(conv.id, "user", "Hello")
    await repo.add_message(conv.id, "assistant", "Hi there")

    detail = await repo.get_by_id(conv.id)
    assert detail is not None
    assert len(detail.messages) == 2


@pytest.mark.asyncio
async def test_delete_all_conversations(db_session: AsyncSession) -> None:
    repo = ConversationRepository(db_session)
    await repo.create("A")
    await repo.create("B")
    count = await repo.delete_all()
    assert count == 2
    assert len(await repo.list_all()) == 0
