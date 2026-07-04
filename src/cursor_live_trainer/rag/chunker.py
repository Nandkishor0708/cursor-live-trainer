"""Section-aware transcript chunking."""

from uuid import uuid4

from langchain_text_splitters import RecursiveCharacterTextSplitter

from cursor_live_trainer.config import Settings
from cursor_live_trainer.schemas import DocumentChunk, TranscriptSection


class TranscriptChunker:
    """Chunk transcript sections while preserving document metadata."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def chunk_sections(
        self,
        sections: list[TranscriptSection],
        document_id: str,
        document_name: str,
        source_file: str,
        module: str | None = None,
        trainer: str | None = None,
    ) -> list[DocumentChunk]:
        """Create document chunks with section metadata."""
        if not sections:
            return []

        chunks: list[DocumentChunk] = []
        for section in sections:
            if not section.text.strip():
                continue
            text_chunks = self._splitter.split_text(section.text)
            for text in text_chunks:
                if not text.strip():
                    continue
                chunks.append(
                    DocumentChunk(
                        chunk_id=str(uuid4()),
                        text=text,
                        document_id=document_id,
                        document_name=document_name,
                        module=module,
                        trainer=trainer,
                        section_heading=section.heading,
                        paragraph_index=section.paragraph_index,
                        source_file=source_file,
                    )
                )
        return chunks
