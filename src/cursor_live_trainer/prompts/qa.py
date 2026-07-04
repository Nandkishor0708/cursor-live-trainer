"""Question answering prompt templates."""

from cursor_live_trainer.schemas import SourceCitation


def format_context(sources: list[SourceCitation]) -> str:
    """Format retrieved chunks into context block."""
    if not sources:
        return "No context available."
    blocks: list[str] = []
    for i, source in enumerate(sources, start=1):
        section_ref = source.section_heading or "N/A"
        paragraph_ref = (
            f"Paragraph {source.paragraph_index + 1}"
            if source.paragraph_index is not None
            else "N/A"
        )
        blocks.append(
            f"[Source {i}]\n"
            f"Document: {source.document_name}\n"
            f"Section: {section_ref}\n"
            f"Location: {paragraph_ref}\n"
            f"Module: {source.module or 'N/A'}\n"
            f"Trainer: {source.trainer or 'N/A'}\n"
            f"Content:\n{source.content or source.excerpt}\n"
        )
    return "\n".join(blocks)


def build_qa_prompt(question: str, sources: list[SourceCitation], history: str = "") -> str:
    """Build user prompt for grounded question answering."""
    context = format_context(sources)
    history_block = f"\nConversation history:\n{history}\n" if history else ""
    return (
        f"{history_block}"
        f"Context from training transcripts:\n{context}\n\n"
        f"User question: {question}\n\n"
        "Answer using only the context above. Include document name and section references."
    )
