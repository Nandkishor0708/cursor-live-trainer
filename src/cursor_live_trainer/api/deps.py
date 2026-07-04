"""FastAPI dependency injection."""

from collections.abc import AsyncGenerator
from functools import lru_cache

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from cursor_live_trainer.config import Settings, get_settings
from cursor_live_trainer.embeddings import EmbeddingService
from cursor_live_trainer.ingestion import DocxParser, IngestionPipeline
from cursor_live_trainer.llm import create_llm_provider
from cursor_live_trainer.rag import RAGChain, TranscriptChunker
from cursor_live_trainer.repositories import (
    ConversationRepository,
    DocumentRepository,
    MetricsRepository,
    get_db_session,
)
from cursor_live_trainer.services import (
    ChatService,
    ConversationService,
    DocumentProcessingService,
    IndexingService,
    RetrievalService,
)
from cursor_live_trainer.vectorstore import ChromaStore


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_db_session():
        yield session


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService(get_settings())


@lru_cache
def get_chroma_store() -> ChromaStore:
    return ChromaStore(get_settings(), get_embedding_service())


def get_document_repository(session: AsyncSession = Depends(get_session)) -> DocumentRepository:
    return DocumentRepository(session)


def get_conversation_repository(
    session: AsyncSession = Depends(get_session),
) -> ConversationRepository:
    return ConversationRepository(session)


def get_metrics_repository(session: AsyncSession = Depends(get_session)) -> MetricsRepository:
    return MetricsRepository(session)


def get_retrieval_service(
    document_repository: DocumentRepository = Depends(get_document_repository),
    settings: Settings = Depends(get_settings),
) -> RetrievalService:
    return RetrievalService(get_chroma_store(), document_repository, settings)


def get_conversation_service(
    repository: ConversationRepository = Depends(get_conversation_repository),
    settings: Settings = Depends(get_settings),
) -> ConversationService:
    return ConversationService(repository, settings)


def get_rag_chain(settings: Settings = Depends(get_settings)) -> RAGChain:
    return RAGChain(create_llm_provider(settings), settings)


def get_chat_service(
    conversation_service: ConversationService = Depends(get_conversation_service),
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
    rag_chain: RAGChain = Depends(get_rag_chain),
    metrics_repository: MetricsRepository = Depends(get_metrics_repository),
) -> ChatService:
    return ChatService(conversation_service, retrieval_service, rag_chain, metrics_repository)


def get_document_processing_service(
    repository: DocumentRepository = Depends(get_document_repository),
    settings: Settings = Depends(get_settings),
) -> DocumentProcessingService:
    return DocumentProcessingService(repository, settings)


def get_indexing_service(
    document_repository: DocumentRepository = Depends(get_document_repository),
    settings: Settings = Depends(get_settings),
) -> IndexingService:
    pipeline = IngestionPipeline(DocxParser())
    chunker = TranscriptChunker(settings)
    return IndexingService(
        document_repository,
        pipeline,
        chunker,
        get_chroma_store(),
        settings,
    )
