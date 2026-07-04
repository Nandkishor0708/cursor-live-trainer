"""Input sanitization utilities."""

import html
import re

_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def sanitize_text(text: str, max_length: int = 10000) -> str:
    """Sanitize user-provided text input."""
    cleaned = _CONTROL_CHARS.sub("", text.strip())
    cleaned = html.escape(cleaned)
    return cleaned[:max_length]
