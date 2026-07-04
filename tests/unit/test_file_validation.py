"""Unit tests for file validation."""

import pytest

from cursor_live_trainer.config import Settings, get_settings
from cursor_live_trainer.exceptions import ValidationError
from cursor_live_trainer.utils.file_validation import safe_filename, validate_document_file


@pytest.fixture
def settings(monkeypatch) -> Settings:
    monkeypatch.setenv("MAX_UPLOAD_SIZE_MB", "10")
    monkeypatch.setenv("ALLOWED_DOCUMENT_EXTENSIONS", "docx")
    get_settings.cache_clear()
    return get_settings()


def test_validate_document_file_valid(settings: Settings) -> None:
    validate_document_file("training.docx", 1024, settings)


def test_validate_document_file_invalid_extension(settings: Settings) -> None:
    with pytest.raises(ValidationError, match="Unsupported"):
        validate_document_file("training.pdf", 1024, settings)


def test_validate_document_file_too_large(settings: Settings) -> None:
    with pytest.raises(ValidationError, match="exceeds"):
        validate_document_file("training.docx", 20 * 1024 * 1024, settings)


def test_safe_filename() -> None:
    assert safe_filename("../../evil.docx") == "evil.docx"
    assert safe_filename("my transcript (1).docx") == "my_transcript__1_.docx"
