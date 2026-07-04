"""Query parsing helpers for retrieval."""

import re

SESSION_PATTERN = re.compile(r"\bsession\s*(\d+)\b", re.IGNORECASE)
SUMMARY_PATTERN = re.compile(
    r"\b(summary|summarize|summarise|overview|recap|highlights?|key points?)\b",
    re.IGNORECASE,
)
DOCUMENT_SCOPED_THRESHOLD = 0.1


def extract_session_number(query: str) -> int | None:
    """Extract a session number reference such as 11 from 'session 11'."""
    match = SESSION_PATTERN.search(query)
    if match:
        return int(match.group(1))
    return None


def extract_document_name(query: str) -> str | None:
    """Extract a document display name reference such as 'session 11' from the query."""
    session_number = extract_session_number(query)
    if session_number is not None:
        return f"session {session_number}"
    return None


def is_summary_query(query: str) -> bool:
    """Return True when the user is asking for a summary or overview."""
    return SUMMARY_PATTERN.search(query) is not None


def is_session_scoped_query(query: str) -> bool:
    """Return True when the query references a specific training session."""
    return extract_session_number(query) is not None


def is_session_summary_query(query: str) -> bool:
    """Return True when the user asks for a summary of a specific session."""
    return is_summary_query(query) and is_session_scoped_query(query)
