"""Unit tests for DOCX parser."""

from pathlib import Path

import pytest
from docx import Document

from cursor_live_trainer.ingestion.docx_parser import DocxParser


@pytest.fixture
def sample_docx(tmp_path: Path) -> Path:
    file_path = tmp_path / "session1.docx"
    doc = Document()
    doc.add_heading("Introduction", level=1)
    doc.add_paragraph("Cursor tab completion helps you write code faster.")
    doc.add_paragraph("Use Cmd+K to open the inline editor.")
    doc.save(file_path)
    return file_path


def test_parse_docx(sample_docx: Path) -> None:
    parser = DocxParser()
    sections = parser.parse(sample_docx)
    assert len(sections) >= 2
    assert any("tab completion" in s.text for s in sections)


def test_parse_empty_docx(tmp_path: Path) -> None:
    file_path = tmp_path / "empty.docx"
    doc = Document()
    doc.add_paragraph("   ")
    doc.save(file_path)

    parser = DocxParser()
    with pytest.raises(Exception, match="no readable text"):
        parser.parse(file_path)
