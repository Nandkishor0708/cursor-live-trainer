"""Unit tests for RAG chain."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from cursor_live_trainer.config import Settings, get_settings
from cursor_live_trainer.config.constants import UNAVAILABLE_ANSWER
from cursor_live_trainer.rag.chain import RAGChain
from cursor_live_trainer.schemas import SourceCitation


@pytest.fixture
def settings(monkeypatch) -> Settings:
    monkeypatch.setenv("SIMILARITY_THRESHOLD", "0.7")
    get_settings.cache_clear()
    return Settings(similarity_threshold=0.7)


@pytest.fixture
def rag_chain(settings: Settings) -> RAGChain:
    llm = MagicMock()
    llm.generate = AsyncMock(return_value="Test answer")
    llm.stream = AsyncMock()
    return RAGChain(llm, settings)


def test_filter_sources_below_threshold(rag_chain: RAGChain) -> None:
    sources = [
        SourceCitation(
            document_id="1",
            document_name="Session 1",
            chunk_id="c1",
            excerpt="text",
            content="text",
            relevance_score=0.5,
        ),
        SourceCitation(
            document_id="1",
            document_name="Session 1",
            chunk_id="c2",
            excerpt="text",
            content="text",
            relevance_score=0.9,
        ),
    ]
    filtered = rag_chain.filter_sources(sources)
    assert len(filtered) == 1
    assert filtered[0].relevance_score == 0.9


def test_filter_sources_session_scoped_uses_lower_threshold(rag_chain: RAGChain) -> None:
    sources = [
        SourceCitation(
            document_id="1",
            document_name="Session 11",
            chunk_id="c1",
            excerpt="text",
            content="text",
            relevance_score=0.15,
        ),
    ]
    filtered = rag_chain.filter_sources(sources, "what was covered in session 11")
    assert len(filtered) == 1


def test_filter_sources_session_summary_requires_substantive_content(rag_chain: RAGChain) -> None:
    substantive = (
        "Mohammed Nizamuddin 0:05In this session we covered Cursor rules, MCP servers, "
        "and how to configure project-level guidance for the agent workflow."
    )
    sources = [
        SourceCitation(
            document_id="1",
            document_name="Session 12",
            chunk_id="c1",
            excerpt=substantive[:300],
            content=substantive,
            relevance_score=0.8,
        ),
        SourceCitation(
            document_id="1",
            document_name="Session 12",
            chunk_id="c2",
            excerpt="52m 26s",
            content="52m 26s",
            relevance_score=0.9,
        ),
    ]
    filtered = rag_chain.filter_sources(sources, "Provide summary of Session 12")
    assert len(filtered) == 1
    assert filtered[0].chunk_id == "c1"


def test_compute_confidence(rag_chain: RAGChain) -> None:
    sources = [
        SourceCitation(
            document_id="1",
            document_name="Session 1",
            chunk_id="c1",
            excerpt="text",
            content="text",
            relevance_score=0.8,
        ),
        SourceCitation(
            document_id="1",
            document_name="Session 1",
            chunk_id="c2",
            excerpt="text",
            content="text",
            relevance_score=0.6,
        ),
    ]
    confidence = rag_chain.compute_confidence(sources)
    assert confidence == 0.7


@pytest.mark.asyncio
async def test_generate_answer_no_sources(rag_chain: RAGChain) -> None:
    answer, confidence = await rag_chain.generate_answer("question", [])
    assert answer == UNAVAILABLE_ANSWER
    assert confidence is None
