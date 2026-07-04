"""Document upload and indexing service."""

import uuid
from pathlib import Path

import aiofiles
from fastapi import UploadFile

from cursor_live_trainer.config import Settings
from cursor_live_trainer.repositories import DocumentRepository
from cursor_live_trainer.schemas import DocumentUploadResponse
from cursor_live_trainer.utils import safe_filename, validate_document_file


class DocumentProcessingService:
    """Handle DOCX transcript uploads and file storage."""

    def __init__(self, document_repository: DocumentRepository, settings: Settings) -> None:
        self._document_repo = document_repository
        self._settings = settings

    async def upload_document(
        self,
        file: UploadFile,
        display_name: str | None = None,
        module: str | None = None,
        trainer: str | None = None,
    ) -> DocumentUploadResponse:
        """Save uploaded DOCX file and create metadata record."""
        filename = safe_filename(file.filename or "transcript.docx")
        content = await file.read()
        validate_document_file(filename, len(content), self._settings)

        document_id = str(uuid.uuid4())
        document_dir = self._settings.upload_dir / document_id
        document_dir.mkdir(parents=True, exist_ok=True)
        file_path = document_dir / filename

        async with aiofiles.open(file_path, "wb") as f:
            await f.write(content)

        document = await self._document_repo.create(
            filename=filename,
            display_name=display_name or Path(filename).stem,
            file_path=str(file_path),
            module=module,
            trainer=trainer,
        )

        return DocumentUploadResponse(
            id=document.id,
            filename=document.filename,
            display_name=document.display_name,
            status=document.status,
            message="Transcript uploaded successfully. Run indexing to make it searchable.",
        )
