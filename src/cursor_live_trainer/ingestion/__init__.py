"""Ingestion package."""

from cursor_live_trainer.ingestion.docx_parser import DocxParser
from cursor_live_trainer.ingestion.pipeline import IngestionPipeline

__all__ = ["DocxParser", "IngestionPipeline"]
