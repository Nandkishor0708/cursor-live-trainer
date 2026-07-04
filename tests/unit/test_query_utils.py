"""Unit tests for query parsing helpers."""

from cursor_live_trainer.rag.query_utils import (
    extract_document_name,
    extract_session_number,
    is_session_scoped_query,
    is_summary_query,
)


def test_extract_session_number() -> None:
    assert extract_session_number("Provide summary of session 11") == 11
    assert extract_session_number("What was covered in Session 3?") == 3
    assert extract_session_number("How does tab completion work?") is None


def test_extract_document_name() -> None:
    assert extract_document_name("summary of session 11") == "session 11"


def test_is_summary_query() -> None:
    assert is_summary_query("Provide summary of session 11") is True
    assert is_summary_query("Give me an overview of session 2") is True
    assert is_summary_query("How do I use tab completion?") is False


def test_is_session_scoped_query() -> None:
    assert is_session_scoped_query("Provide summary of session 11") is True
    assert is_session_scoped_query("How do I use tab completion?") is False


def test_is_session_summary_query() -> None:
    from cursor_live_trainer.rag.query_utils import is_session_summary_query

    assert is_session_summary_query("Provide summary of Session 12") is True
    assert is_session_summary_query("How do I use tab completion?") is False
