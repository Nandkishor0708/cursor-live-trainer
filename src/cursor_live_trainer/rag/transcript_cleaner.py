"""Transcript cleaning utilities."""

import re

_FILLER_PATTERN = re.compile(r"\b(uh|um|erm|like)\b", re.IGNORECASE)
_MULTI_SPACE = re.compile(r"\s+")


def clean_transcript(text: str) -> str:
    """Clean transcript text for indexing."""
    cleaned = _FILLER_PATTERN.sub("", text)
    cleaned = _MULTI_SPACE.sub(" ", cleaned)
    return cleaned.strip()


def clean_sections(sections: list) -> list:
    """Clean all transcript sections in place."""
    for section in sections:
        section.text = clean_transcript(section.text)
    return [s for s in sections if s.text]
