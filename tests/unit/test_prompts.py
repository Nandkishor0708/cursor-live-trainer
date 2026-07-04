"""Unit tests for prompt templates."""

from cursor_live_trainer.prompts import build_qa_prompt, parse_follow_up_response
from cursor_live_trainer.schemas import SourceCitation


def test_build_qa_prompt_includes_context() -> None:
    sources = [
        SourceCitation(
            document_id="1",
            document_name="Session 1",
            section_heading="Tab Completion",
            paragraph_index=3,
            chunk_id="c1",
            excerpt="Cursor tab completion",
            content="Cursor tab completion works by predicting the next edit.",
            relevance_score=0.9,
            module="Basics",
            trainer="Alice",
        ),
    ]
    prompt = build_qa_prompt("How does tab work?", sources)
    assert "Session 1" in prompt
    assert "tab completion" in prompt
    assert "How does tab work?" in prompt


def test_parse_follow_up_response() -> None:
    response = 'Here are questions: ["Q1?", "Q2?", "Q3?"]'
    result = parse_follow_up_response(response)
    assert len(result) == 3
    assert result[0] == "Q1?"
