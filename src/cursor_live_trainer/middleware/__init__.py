"""Middleware package."""

from cursor_live_trainer.middleware.cors import setup_cors
from cursor_live_trainer.middleware.request_logging import RequestLoggingMiddleware

__all__ = ["RequestLoggingMiddleware", "setup_cors"]
