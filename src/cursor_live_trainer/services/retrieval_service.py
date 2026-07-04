"""Retrieval service for semantic search."""

from cursor_live_trainer.config import Settings
from cursor_live_trainer.rag.chunk_quality import is_substantive_content, sample_chunks_evenly
from cursor_live_trainer.rag.query_utils import (
    DOCUMENT_SCOPED_THRESHOLD,
    extract_session_number,
    is_session_scoped_query,
    is_session_summary_query,
    is_summary_query,
)
from cursor_live_trainer.repositories import DocumentRepository
from cursor_live_trainer.schemas import DocumentResponse, SourceCitation
from cursor_live_trainer.vectorstore import ChromaStore

_SESSION_SUMMARY_SCORE = 0.8


class RetrievalService:
    """Retrieve relevant document chunks from vector store."""

    def __init__(
        self,
        vector_store: ChromaStore,
        document_repository: DocumentRepository,
        settings: Settings,
    ) -> None:
        self._vector_store = vector_store
        self._document_repository = document_repository
        self._settings = settings

    async def retrieve(self, query: str, top_k: int | None = None) -> list[SourceCitation]:
        """Perform semantic similarity search, with session-aware boosting."""
        k = top_k or self._settings.top_k
        if is_summary_query(query):
            k = max(k, self._settings.summary_top_k)

        session_number = extract_session_number(query)
        if session_number is not None:
            document = await self._document_repository.find_by_session_number(session_number)
            if document:
                if is_session_summary_query(query):
                    return await self._retrieve_session_summary(document, k)
                scoped = await self._vector_store.similarity_search_by_document_id(
                    query,
                    document_id=document.id,
                    top_k=k,
                )
                global_sources = await self._vector_store.similarity_search(query, top_k=k)
                return self._merge_sources(global_sources, scoped, k)

        return await self._vector_store.similarity_search(query, top_k=k)

    async def _retrieve_session_summary(
        self,
        document: DocumentResponse,
        limit: int,
    ) -> list[SourceCitation]:
        """Build a broad, substantive sample of chunks for session summaries."""
        all_chunks = await self._vector_store.get_chunks_by_document_id(document.id)
        substantive = [chunk for chunk in all_chunks if is_substantive_content(chunk.content)]

        if not substantive:
            substantive = sorted(all_chunks, key=lambda chunk: len(chunk.content), reverse=True)

        selected = sample_chunks_evenly(substantive, limit)
        for chunk in selected:
            chunk.relevance_score = _SESSION_SUMMARY_SCORE
        return selected

    def filter_by_threshold(self, sources: list[SourceCitation], query: str = "") -> list[SourceCitation]:
        """Filter sources by configured similarity threshold."""
        if is_session_summary_query(query):
            return sources
        threshold = self._settings.similarity_threshold
        if is_session_scoped_query(query):
            threshold = min(threshold, DOCUMENT_SCOPED_THRESHOLD)
        return [source for source in sources if source.relevance_score >= threshold]

    @staticmethod
    def _merge_sources(
        primary: list[SourceCitation],
        secondary: list[SourceCitation],
        top_k: int,
    ) -> list[SourceCitation]:
        """Merge and deduplicate sources, keeping the highest score per chunk."""
        by_chunk: dict[str, SourceCitation] = {}
        for source in primary + secondary:
            existing = by_chunk.get(source.chunk_id)
            if existing is None or source.relevance_score > existing.relevance_score:
                by_chunk[source.chunk_id] = source
        return sorted(by_chunk.values(), key=lambda source: source.relevance_score, reverse=True)[:top_k]
