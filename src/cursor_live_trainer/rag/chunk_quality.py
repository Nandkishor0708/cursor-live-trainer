"""Chunk quality heuristics for retrieval."""

import re

MIN_SUBSTANTIVE_LENGTH = 80

_TIMESTAMP_PATTERN = re.compile(
    r"^(\d+m\s+\d+s|\w+\s+\d{1,2},\s+\d{4},?\s+\d{1,2}:\d{2}(?:AM|PM)?)$",
    re.IGNORECASE,
)
_META_PATTERN = re.compile(
    r"(started transcription|stopped transcription|Meeting Recording)$",
    re.IGNORECASE,
)
_SHORT_UTTERANCE_PATTERN = re.compile(
    r"^.+\d{1,2}:\d{2}(?::\d{2})?\s*(yes|no|yeah|yep|mhm|mm-hmm|thank you|thanks|okay|ok)\.?$",
    re.IGNORECASE,
)


def is_substantive_content(content: str) -> bool:
    """Return True when chunk text has enough signal for summarization or Q&A."""
    text = content.strip()
    if len(text) < MIN_SUBSTANTIVE_LENGTH:
        return False
    if _TIMESTAMP_PATTERN.match(text):
        return False
    if _META_PATTERN.search(text):
        return False
    if _SHORT_UTTERANCE_PATTERN.match(text):
        return False
    return True


def sample_chunks_evenly[T](chunks: list[T], limit: int) -> list[T]:
    """Evenly sample items across a list to maximize coverage."""
    if limit <= 0 or not chunks:
        return []
    if len(chunks) <= limit:
        return list(chunks)
    step = len(chunks) / limit
    return [chunks[int(index * step)] for index in range(limit)]
