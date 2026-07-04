"""Document ingestion pipeline."""

from pathlib import Path

from loguru import logger

from cursor_live_trainer.ingestion.docx_parser import DocxParser
from cursor_live_trainer.schemas import TranscriptSection


class IngestionPipeline:
    """Orchestrate DOCX transcript parsing."""

    def __init__(self, docx_parser: DocxParser) -> None:
        self._parser = docx_parser

    async def process_document(self, file_path: Path) -> list[TranscriptSection]:
        """Parse a DOCX transcript file."""
        sections = self._parser.parse(file_path)
        logger.info("Ingestion pipeline completed for {}", file_path.name)
        return sections
