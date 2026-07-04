"""Unit tests for transcript chunker."""

from cursor_live_trainer.config import Settings
from cursor_live_trainer.rag.chunker import TranscriptChunker
from cursor_live_trainer.schemas import TranscriptSection


def test_chunk_sections() -> None:
    settings = Settings(_env_file=None, chunk_size=50, chunk_overlap=10)
    chunker = TranscriptChunker(settings)
    sections = [
        TranscriptSection(
            paragraph_index=0,
            heading="Introduction",
            text="Hello world this is a test transcript section.",
        ),
        TranscriptSection(
            paragraph_index=1,
            heading="Introduction",
            text="More content here for chunking purposes.",
        ),
    ]
    chunks = chunker.chunk_sections(
        sections=sections,
        document_id="doc-1",
        document_name="Session 1",
        source_file="session1.docx",
    )
    assert len(chunks) >= 1
    assert chunks[0].document_id == "doc-1"
    assert chunks[0].document_name == "Session 1"
    assert chunks[0].section_heading == "Introduction"


def test_chunk_empty_sections() -> None:
    settings = Settings(_env_file=None)
    chunker = TranscriptChunker(settings)
    assert chunker.chunk_sections([], "id", "name", "file.docx") == []
