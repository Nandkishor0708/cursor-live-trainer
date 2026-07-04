"""Summarization prompt templates."""


def build_transcript_summary_prompt(transcript: str) -> str:
    """Build prompt for transcript summarization."""
    return f"Summarize the following Cursor IDE training transcript:\n\n{transcript[:8000]}"
