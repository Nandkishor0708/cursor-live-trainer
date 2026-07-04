"""DOCX transcript parser."""

from pathlib import Path

from docx import Document as DocxDocument
from loguru import logger

from cursor_live_trainer.exceptions import IndexingError
from cursor_live_trainer.schemas import TranscriptSection


class DocxParser:
    """Parse .docx transcript files into structured sections."""

    def parse(self, file_path: Path) -> list[TranscriptSection]:
        """Extract paragraphs and headings from a DOCX file."""
        logger.info("Parsing DOCX transcript: {}", file_path)
        try:
            document = DocxDocument(str(file_path))
        except Exception as exc:
            raise IndexingError(f"Failed to open DOCX file: {exc}") from exc

        sections: list[TranscriptSection] = []
        current_heading: str | None = None
        paragraph_index = 0

        for block in document.element.body:
            tag = block.tag.split("}")[-1] if "}" in block.tag else block.tag
            if tag == "p":
                text = self._paragraph_text(block)
                if not text:
                    continue
                if self._is_heading_style(block):
                    current_heading = text
                    continue
                sections.append(
                    TranscriptSection(
                        paragraph_index=paragraph_index,
                        heading=current_heading,
                        text=text,
                    )
                )
                paragraph_index += 1

        if not sections:
            full_text = "\n".join(p.text.strip() for p in document.paragraphs if p.text.strip())
            if not full_text:
                raise IndexingError("DOCX file contains no readable text")
            sections.append(
                TranscriptSection(paragraph_index=0, heading=None, text=full_text)
            )

        logger.info("Parsed {} sections from {}", len(sections), file_path.name)
        return sections

    @staticmethod
    def _paragraph_text(block) -> str:
        texts: list[str] = []
        for node in block.iter():
            if node.tag.endswith("}t") and node.text:
                texts.append(node.text)
        return "".join(texts).strip()

    @staticmethod
    def _is_heading_style(block) -> bool:
        style_elem = block.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pStyle")
        if style_elem is None:
            return False
        style_val = style_elem.get(
            "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val", ""
        )
        return style_val.lower().startswith("heading")
