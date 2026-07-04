"""Document indexing service."""

from pathlib import Path

from loguru import logger

from cursor_live_trainer.config import Settings
from cursor_live_trainer.exceptions import NotFoundError
from cursor_live_trainer.ingestion import IngestionPipeline
from cursor_live_trainer.models import DocumentStatus
from cursor_live_trainer.rag import TranscriptChunker, clean_sections
from cursor_live_trainer.repositories import DocumentRepository
from cursor_live_trainer.schemas import (
    DocumentResponse,
    IndexingFailure,
    IndexingResponse,
    ReindexResponse,
)
from cursor_live_trainer.vectorstore import ChromaStore


class IndexingService:
    """Orchestrate document indexing pipeline."""

    @staticmethod
    def _format_error(exc: Exception) -> str:
        message = getattr(exc, "message", None)
        if message:
            return str(message)
        text = str(exc).strip()
        return text or repr(exc)

    def __init__(
        self,
        document_repository: DocumentRepository,
        ingestion_pipeline: IngestionPipeline,
        chunker: TranscriptChunker,
        vector_store: ChromaStore,
        settings: Settings,
    ) -> None:
        self._document_repo = document_repository
        self._pipeline = ingestion_pipeline
        self._chunker = chunker
        self._vector_store = vector_store
        self._settings = settings

    async def index_document(self, document_id: str) -> DocumentResponse:
        """Index a single document through the full pipeline."""
        document = await self._document_repo.get_by_id(document_id)
        if not document:
            raise NotFoundError(f"Document {document_id} not found")

        try:
            await self._document_repo.update_status(document_id, DocumentStatus.PARSING.value)

            sections = await self._pipeline.process_document(Path(document.file_path))
            sections = clean_sections(sections)
            await self._document_repo.save_sections(document_id, sections)

            await self._document_repo.update_status(document_id, DocumentStatus.INDEXING.value)
            chunks = self._chunker.chunk_sections(
                sections=sections,
                document_id=document_id,
                document_name=document.display_name,
                source_file=document.filename,
                module=document.module,
                trainer=document.trainer,
            )
            await self._vector_store.delete_by_document_id(document_id)
            await self._vector_store.add_chunks(chunks)

            await self._document_repo.mark_indexed(document_id)
            logger.info("Successfully indexed document {}", document_id)
            result = await self._document_repo.get_by_id(document_id)
            return result  # type: ignore[return-value]
        except Exception as exc:
            error_message = self._format_error(exc)
            await self._document_repo.update_status(
                document_id,
                DocumentStatus.FAILED.value,
                error_message=error_message,
            )
            raise

    async def index_pending_documents(self) -> IndexingResponse:
        """Index all pending documents."""
        pending = await self._document_repo.list_by_status(DocumentStatus.PENDING.value)
        failed = await self._document_repo.list_by_status(DocumentStatus.FAILED.value)
        to_index = pending + failed

        indexed_count = 0
        failed_count = 0
        failures: list[IndexingFailure] = []
        for document in to_index:
            try:
                await self.index_document(document.id)
                indexed_count += 1
            except Exception as exc:
                error = self._format_error(exc)
                logger.error("Failed to index document {}: {}", document.id, error)
                failed_count += 1
                failures.append(
                    IndexingFailure(
                        document_id=document.id,
                        display_name=document.display_name,
                        error=error,
                    )
                )

        message = f"Indexed {indexed_count} documents, {failed_count} failed"
        if failures:
            message += f": {failures[0].error}"

        return IndexingResponse(
            indexed_count=indexed_count,
            failed_count=failed_count,
            message=message,
            failures=failures,
        )

    async def reindex_all(self) -> ReindexResponse:
        """Rebuild entire vector index from all documents."""
        await self._vector_store.clear_all()
        documents = await self._document_repo.list_all()
        count = 0
        for document in documents:
            await self._document_repo.update_status(document.id, DocumentStatus.PENDING.value)
            try:
                await self.index_document(document.id)
                count += 1
            except Exception as exc:
                logger.error("Reindex failed for {}: {}", document.id, exc)
        return ReindexResponse(
            reindexed_documents=count,
            message=f"Reindexed {count} documents",
        )

    async def delete_document(self, document_id: str) -> bool:
        """Delete document and its vector chunks."""
        await self._vector_store.delete_by_document_id(document_id)
        return await self._document_repo.delete(document_id)
