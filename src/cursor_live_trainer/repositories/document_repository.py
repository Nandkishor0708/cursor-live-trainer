"""Document repository implementation."""

import re
from datetime import datetime

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from cursor_live_trainer.models import DocumentORM, DocumentStatus
from cursor_live_trainer.schemas import DocumentResponse, TranscriptSection


class DocumentRepository:
    """SQLite-backed document metadata repository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        filename: str,
        display_name: str,
        file_path: str,
        module: str | None = None,
        trainer: str | None = None,
    ) -> DocumentResponse:
        document = DocumentORM(
            filename=filename,
            display_name=display_name,
            file_path=file_path,
            module=module,
            trainer=trainer,
            status=DocumentStatus.PENDING.value,
        )
        self._session.add(document)
        await self._session.commit()
        await self._session.refresh(document)
        return self._to_response(document)

    async def get_by_id(self, document_id: str) -> DocumentResponse | None:
        result = await self._session.execute(
            select(DocumentORM).where(DocumentORM.id == document_id)
        )
        document = result.scalar_one_or_none()
        return self._to_response(document) if document else None

    async def list_all(self) -> list[DocumentResponse]:
        result = await self._session.execute(
            select(DocumentORM).order_by(DocumentORM.created_at.desc())
        )
        return [self._to_response(d) for d in result.scalars().all()]

    async def list_by_status(self, status: str) -> list[DocumentResponse]:
        result = await self._session.execute(
            select(DocumentORM).where(DocumentORM.status == status).order_by(DocumentORM.created_at)
        )
        return [self._to_response(d) for d in result.scalars().all()]

    async def find_by_session_number(self, session_number: int) -> DocumentResponse | None:
        """Find an indexed document whose display name references the given session."""
        pattern = re.compile(rf"\bsession\s*{session_number}\b", re.IGNORECASE)
        result = await self._session.execute(
            select(DocumentORM).order_by(DocumentORM.created_at.desc())
        )
        for document in result.scalars().all():
            if pattern.search(document.display_name) or pattern.search(document.filename):
                return self._to_response(document)
        return None

    async def update_status(
        self,
        document_id: str,
        status: str,
        error_message: str | None = None,
    ) -> None:
        await self._session.execute(
            update(DocumentORM)
            .where(DocumentORM.id == document_id)
            .values(status=status, error_message=error_message)
        )
        await self._session.commit()

    async def mark_indexed(self, document_id: str) -> None:
        await self._session.execute(
            update(DocumentORM)
            .where(DocumentORM.id == document_id)
            .values(
                status=DocumentStatus.INDEXED.value,
                indexed_at=datetime.utcnow(),
                error_message=None,
            )
        )
        await self._session.commit()

    async def delete(self, document_id: str) -> bool:
        result = await self._session.execute(
            delete(DocumentORM).where(DocumentORM.id == document_id)
        )
        await self._session.commit()
        return result.rowcount > 0

    async def count_by_status(self, status: str) -> int:
        result = await self._session.execute(
            select(func.count()).select_from(DocumentORM).where(DocumentORM.status == status)
        )
        return int(result.scalar_one())

    async def save_sections(
        self,
        document_id: str,
        sections: list[TranscriptSection],
    ) -> None:
        from cursor_live_trainer.models import DocumentSectionORM

        await self._session.execute(
            delete(DocumentSectionORM).where(DocumentSectionORM.document_id == document_id)
        )
        for section in sections:
            self._session.add(
                DocumentSectionORM(
                    document_id=document_id,
                    paragraph_index=section.paragraph_index,
                    heading=section.heading,
                    text=section.text,
                )
            )
        await self._session.commit()

    @staticmethod
    def _to_response(document: DocumentORM) -> DocumentResponse:
        return DocumentResponse(
            id=document.id,
            filename=document.filename,
            display_name=document.display_name,
            module=document.module,
            trainer=document.trainer,
            status=document.status,
            file_path=document.file_path,
            created_at=document.created_at,
            indexed_at=document.indexed_at,
            error_message=document.error_message,
        )
