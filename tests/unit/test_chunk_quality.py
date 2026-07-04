"""Unit tests for chunk quality helpers."""

from cursor_live_trainer.rag.chunk_quality import is_substantive_content, sample_chunks_evenly


def test_is_substantive_content_rejects_timestamps() -> None:
    assert is_substantive_content("52m 26s") is False
    assert is_substantive_content("May 29, 2026, 12:47PM") is False


def test_is_substantive_content_rejects_short_utterances() -> None:
    assert is_substantive_content("Mohammed Nizamuddin 2:45Thank you.") is False
    assert is_substantive_content("Vidhan Dosi 2:46Yeah.") is False


def test_is_substantive_content_accepts_long_transcript_text() -> None:
    text = (
        "Mohammed Nizamuddin 0:05Let me share my screen. In the last session, we discussed "
        "Cursor rules and how to configure project-level guidance for the agent."
    )
    assert is_substantive_content(text) is True


def test_sample_chunks_evenly() -> None:
    items = list(range(10))
    sampled = sample_chunks_evenly(items, 5)
    assert sampled == [0, 2, 4, 6, 8]
