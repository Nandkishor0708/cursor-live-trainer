"""Reindex all documents in the knowledge base."""

import asyncio

from cursor_live_trainer.config import get_settings
from cursor_live_trainer.embeddings import EmbeddingService
from cursor_live_trainer.ingestion import DocxParser, IngestionPipeline
from cursor_live_trainer.logging import setup_logging
from cursor_live_trainer.rag import TranscriptChunker
from cursor_live_trainer.repositories import get_session_factory, init_database
from cursor_live_trainer.repositories.document_repository import DocumentRepository
from cursor_live_trainer.services.indexing_service import IndexingService
from cursor_live_trainer.vectorstore import ChromaStore


async def main() -> None:
    setup_logging()
    settings = get_settings()
    await init_database()

    factory = get_session_factory()
    async with factory() as session:
        document_repo = DocumentRepository(session)
        pipeline = IngestionPipeline(DocxParser())
        chunker = TranscriptChunker(settings)
        vector_store = ChromaStore(settings, EmbeddingService(settings))
        service = IndexingService(document_repo, pipeline, chunker, vector_store, settings)
        result = await service.reindex_all()
        print(result.message)


if __name__ == "__main__":
    asyncio.run(main())
