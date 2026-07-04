"""File validation utilities."""

from pathlib import Path

from cursor_live_trainer.config import Settings
from cursor_live_trainer.exceptions import ValidationError


def validate_document_file(filename: str, file_size: int, settings: Settings) -> None:
    """Validate uploaded transcript document extension and size."""
    if not filename:
        raise ValidationError("Filename is required")

    extension = Path(filename).suffix.lstrip(".").lower()
    if extension not in settings.allowed_extensions_list:
        raise ValidationError(
            f"Unsupported file type '.{extension}'. "
            f"Allowed: {', '.join(settings.allowed_extensions_list)}",
        )

    if file_size <= 0:
        raise ValidationError("Empty file uploaded")

    if file_size > settings.max_upload_size_bytes:
        raise ValidationError(
            f"File exceeds maximum size of {settings.max_upload_size_mb} MB",
        )


def safe_filename(filename: str) -> str:
    """Return a filesystem-safe filename."""
    name = Path(filename).name
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in name)
