"""ChromaDB vector store wrapper."""

from uuid import uuid4

import chromadb
from langchain_chroma import Chroma
from langchain_core.documents import Document
from loguru import logger

from cursor_live_trainer.config import Settings
from cursor_live_trainer.config.constants import COLLECTION_NAME
from cursor_live_trainer.embeddings import EmbeddingService
from cursor_live_trainer.schemas import DocumentChunk, SourceCitation

_COLLECTION_CONFIGURATION = {"hnsw": {"space": "cosine"}}


class ChromaStore:
    """Persistent ChromaDB vector store."""

    def __init__(self, settings: Settings, embedding_service: EmbeddingService) -> None:
        self._settings = settings
        self._embedding_service = embedding_service
        settings.vector_db_path.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=str(settings.vector_db_path))
        self._store = Chroma(
            client=self._client,
            collection_name=COLLECTION_NAME,
            embedding_function=embedding_service._embeddings,
            persist_directory=str(settings.vector_db_path),
            collection_configuration=_COLLECTION_CONFIGURATION,
        )

    @staticmethod
    def _build_embed_text(chunk: DocumentChunk) -> str:
        """Prefix chunk text with document metadata to improve retrieval."""
        header_parts = [f"Document: {chunk.document_name}"]
        if chunk.module:
            header_parts.append(f"Module: {chunk.module}")
        if chunk.trainer:
            header_parts.append(f"Trainer: {chunk.trainer}")
        if chunk.section_heading:
            header_parts.append(f"Section: {chunk.section_heading}")
        return f"[{' | '.join(header_parts)}]\n{chunk.text}"

    async def add_chunks(self, chunks: list[DocumentChunk]) -> int:
        if not chunks:
            return 0
        documents = [
            Document(
                page_content=self._build_embed_text(chunk),
                metadata={
                    "document_id": chunk.document_id,
                    "document_name": chunk.document_name,
                    "module": chunk.module or "",
                    "trainer": chunk.trainer or "",
                    "section_heading": chunk.section_heading or "",
                    "paragraph_index": chunk.paragraph_index if chunk.paragraph_index is not None else -1,
                    "chunk_id": chunk.chunk_id,
                    "source_file": chunk.source_file,
                },
            )
            for chunk in chunks
        ]
        ids = [chunk.chunk_id for chunk in chunks]
        await self._store.aadd_documents(documents, ids=ids)
        logger.info("Added {} chunks to vector store", len(chunks))
        return len(chunks)

    async def similarity_search(
        self,
        query: str,
        top_k: int | None = None,
    ) -> list[SourceCitation]:
        k = top_k or self._settings.top_k
        results = await self._store.asimilarity_search_with_relevance_scores(query, k=k)
        return [self._to_citation(doc, score) for doc, score in results]

    @staticmethod
    def _strip_embed_header(page_content: str) -> str:
        """Remove the metadata header prefix added during embedding."""
        if page_content.startswith("[") and "]\n" in page_content:
            return page_content.split("]\n", 1)[1]
        return page_content

    async def get_chunks_by_document_id(self, document_id: str) -> list[SourceCitation]:
        """Return all indexed chunks for a document ordered by paragraph position."""
        collection = self._client.get_or_create_collection(COLLECTION_NAME)
        results = collection.get(
            where={"document_id": document_id},
            include=["documents", "metadatas"],
        )
        citations: list[SourceCitation] = []
        for doc_text, metadata in zip(
            results.get("documents") or [],
            results.get("metadatas") or [],
            strict=True,
        ):
            doc = Document(page_content=doc_text, metadata=metadata)
            citations.append(self._to_citation(doc, score=0.8))
        citations.sort(key=lambda citation: citation.paragraph_index or 0)
        return citations

    async def similarity_search_by_document_id(
        self,
        query: str,
        document_id: str,
        top_k: int | None = None,
    ) -> list[SourceCitation]:
        """Search within a single document by document_id metadata filter."""
        k = top_k or self._settings.top_k
        results = await self._store.asimilarity_search_with_relevance_scores(
            query,
            k=k,
            filter={"document_id": document_id},
        )
        return [self._to_citation(doc, score) for doc, score in results]

    async def similarity_search_by_document_name(
        self,
        query: str,
        document_name: str,
        top_k: int | None = None,
    ) -> list[SourceCitation]:
        """Search within a single document by metadata filter."""
        k = top_k or self._settings.top_k
        results = await self._store.asimilarity_search_with_relevance_scores(
            query,
            k=k,
            filter={"document_name": document_name},
        )
        return [self._to_citation(doc, score) for doc, score in results]

    async def delete_by_document_id(self, document_id: str) -> None:
        collection = self._client.get_or_create_collection(COLLECTION_NAME)
        results = collection.get(where={"document_id": document_id})
        if results and results.get("ids"):
            collection.delete(ids=results["ids"])
            logger.info("Deleted vector chunks for document_id={}", document_id)

    async def clear_all(self) -> None:
        try:
            self._client.delete_collection(COLLECTION_NAME)
        except Exception:
            logger.warning("Collection {} did not exist during clear", COLLECTION_NAME)
        self._store = Chroma(
            client=self._client,
            collection_name=COLLECTION_NAME,
            embedding_function=self._embedding_service._embeddings,
            persist_directory=str(self._settings.vector_db_path),
            collection_configuration=_COLLECTION_CONFIGURATION,
        )

    def count(self) -> int:
        collection = self._client.get_or_create_collection(COLLECTION_NAME)
        return collection.count()

    @staticmethod
    def _to_citation(doc: Document, score: float) -> SourceCitation:
        metadata = doc.metadata
        paragraph_index = metadata.get("paragraph_index", -1)
        content = ChromaStore._strip_embed_header(doc.page_content)
        return SourceCitation(
            document_id=str(metadata.get("document_id", "")),
            document_name=str(metadata.get("document_name", "")),
            module=metadata.get("module") or None,
            trainer=metadata.get("trainer") or None,
            section_heading=metadata.get("section_heading") or None,
            paragraph_index=int(paragraph_index) if paragraph_index >= 0 else None,
            chunk_id=str(metadata.get("chunk_id", uuid4())),
            excerpt=content[:300],
            content=content,
            relevance_score=float(score),
        )
