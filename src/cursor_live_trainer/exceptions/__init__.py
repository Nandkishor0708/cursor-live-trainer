"""Exceptions package."""

from cursor_live_trainer.exceptions.base import (
    AppError,
    ExternalServiceError,
    IndexingError,
    NotFoundError,
    ValidationError,
)
from cursor_live_trainer.exceptions.handlers import register_exception_handlers

__all__ = [
    "AppError",
    "ExternalServiceError",
    "IndexingError",
    "NotFoundError",
    "ValidationError",
    "register_exception_handlers",
]
