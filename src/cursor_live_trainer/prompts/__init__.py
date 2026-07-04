"""Prompt templates package."""

from cursor_live_trainer.prompts.follow_up import build_follow_up_prompt, parse_follow_up_response
from cursor_live_trainer.prompts.qa import build_qa_prompt, format_context
from cursor_live_trainer.prompts.summarization import build_transcript_summary_prompt
from cursor_live_trainer.prompts.system import (
    FOLLOW_UP_SYSTEM_PROMPT,
    KNOWLEDGE_EXTRACTION_SYSTEM_PROMPT,
    QA_SYSTEM_PROMPT,
    SUMMARY_QA_SYSTEM_PROMPT,
    SUMMARIZATION_SYSTEM_PROMPT,
)

__all__ = [
    "FOLLOW_UP_SYSTEM_PROMPT",
    "KNOWLEDGE_EXTRACTION_SYSTEM_PROMPT",
    "QA_SYSTEM_PROMPT",
    "SUMMARY_QA_SYSTEM_PROMPT",
    "SUMMARIZATION_SYSTEM_PROMPT",
    "build_follow_up_prompt",
    "build_qa_prompt",
    "build_transcript_summary_prompt",
    "format_context",
    "parse_follow_up_response",
]
