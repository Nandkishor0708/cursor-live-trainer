"""Unit tests for document repository."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from cursor_live_trainer.models import DocumentStatus
from cursor_live_trainer.repositories.document_repository import DocumentRepository


@pytest.mark.asyncio
async def test_create_and_get_document(db_session: AsyncSession) -> None:
    repo = DocumentRepository(db_session)
    document = await repo.create(
        filename="session1.docx",
        display_name="Session 1",
        file_path="/tmp/session1.docx",
        module="Module 1",
        trainer="Trainer A",
    )
    assert document.id
    assert document.status == DocumentStatus.PENDING.value

    fetched = await repo.get_by_id(document.id)
    assert fetched is not None
    assert fetched.display_name == "Session 1"


@pytest.mark.asyncio
async def test_list_and_delete_document(db_session: AsyncSession) -> None:
    repo = DocumentRepository(db_session)
    document = await repo.create("a.docx", "A", "/tmp/a.docx")
    documents = await repo.list_all()
    assert len(documents) == 1

    deleted = await repo.delete(document.id)
    assert deleted is True
    assert await repo.get_by_id(document.id) is None


@pytest.mark.asyncio
async def test_count_by_status(db_session: AsyncSession) -> None:
    repo = DocumentRepository(db_session)
    await repo.create("a.docx", "A", "/tmp/a.docx")
    count = await repo.count_by_status(DocumentStatus.PENDING.value)
    assert count == 1


@pytest.mark.asyncio
async def test_find_by_session_number(db_session: AsyncSession) -> None:
    repo = DocumentRepository(db_session)
    await repo.create("session11.docx", "Session 11", "/tmp/session11.docx")
    found = await repo.find_by_session_number(11)
    assert found is not None
    assert found.display_name == "Session 11"
    assert await repo.find_by_session_number(99) is None
