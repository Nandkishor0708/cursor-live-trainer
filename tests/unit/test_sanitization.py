"""Unit tests for input sanitization."""

from cursor_live_trainer.utils.sanitization import sanitize_text


def test_sanitize_text_strips_control_chars() -> None:
    result = sanitize_text("hello\x00world")
    assert "\x00" not in result
    assert "hello" in result


def test_sanitize_text_truncates() -> None:
    result = sanitize_text("a" * 20000, max_length=100)
    assert len(result) == 100


def test_sanitize_text_strips_whitespace() -> None:
    assert sanitize_text("  hello  ") == "hello"
