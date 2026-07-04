"""RAG chain orchestration."""

from collections.abc import AsyncIterator

from cursor_live_trainer.config import Settings
from cursor_live_trainer.config.constants import UNAVAILABLE_ANSWER
from cursor_live_trainer.llm import LLMProvider
from cursor_live_trainer.prompts import (
    FOLLOW_UP_SYSTEM_PROMPT,
    QA_SYSTEM_PROMPT,
    SUMMARY_QA_SYSTEM_PROMPT,
    build_follow_up_prompt,
    build_qa_prompt,
    parse_follow_up_response,
)
from cursor_live_trainer.rag.chunk_quality import is_substantive_content
from cursor_live_trainer.rag.query_utils import (
    DOCUMENT_SCOPED_THRESHOLD,
    is_session_scoped_query,
    is_session_summary_query,
    is_summary_query,
)
from cursor_live_trainer.schemas import SourceCitation


class RAGChain:
    """Retrieval-augmented generation chain."""

    def __init__(self, llm: LLMProvider, settings: Settings) -> None:
        self._llm = llm
        self._settings = settings

    def compute_confidence(self, sources: list[SourceCitation]) -> float | None:
        """Compute confidence from retrieval relevance scores."""
        if not sources:
            return None
        scores = [s.relevance_score for s in sources]
        return round(sum(scores) / len(scores), 3)

    def filter_sources(self, sources: list[SourceCitation], question: str = "") -> list[SourceCitation]:
        """Filter sources below similarity threshold."""
        if is_session_summary_query(question):
            return [source for source in sources if is_substantive_content(source.content)]
        threshold = self._settings.similarity_threshold
        if is_session_scoped_query(question):
            threshold = min(threshold, DOCUMENT_SCOPED_THRESHOLD)
        return [source for source in sources if source.relevance_score >= threshold]

    def _system_prompt(self, question: str) -> str:
        """Select the system prompt based on query intent."""
        if is_summary_query(question):
            return SUMMARY_QA_SYSTEM_PROMPT
        return QA_SYSTEM_PROMPT

    async def generate_answer(
        self,
        question: str,
        sources: list[SourceCitation],
        history: str = "",
    ) -> tuple[str, float | None]:
        """Generate grounded answer from retrieved sources."""
        filtered = self.filter_sources(sources, question)
        confidence = self.compute_confidence(filtered)

        if not filtered:
            return UNAVAILABLE_ANSWER, confidence

        prompt = build_qa_prompt(question, filtered, history)
        answer = await self._llm.generate(self._system_prompt(question), prompt)
        return answer, confidence

    async def stream_answer(
        self,
        question: str,
        sources: list[SourceCitation],
        history: str = "",
    ) -> AsyncIterator[str]:
        """Stream grounded answer tokens."""
        filtered = self.filter_sources(sources, question)
        if not filtered:
            yield UNAVAILABLE_ANSWER
            return

        prompt = build_qa_prompt(question, filtered, history)
        async for token in self._llm.stream(self._system_prompt(question), prompt):
            yield token

    async def generate_follow_ups(self, question: str, answer: str) -> list[str]:
        """Generate suggested follow-up questions."""
        if answer == UNAVAILABLE_ANSWER:
            return []
        prompt = build_follow_up_prompt(question, answer)
        response = await self._llm.generate(FOLLOW_UP_SYSTEM_PROMPT, prompt)
        return parse_follow_up_response(response)
