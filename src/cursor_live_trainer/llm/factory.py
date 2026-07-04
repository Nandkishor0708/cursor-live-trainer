"""LLM provider factory."""

from cursor_live_trainer.config import Settings
from cursor_live_trainer.exceptions import ValidationError
from cursor_live_trainer.llm.anthropic_provider import AnthropicProvider
from cursor_live_trainer.llm.base import LLMProvider
from cursor_live_trainer.llm.openai_provider import OpenAIProvider


def create_llm_provider(settings: Settings) -> LLMProvider:
    """Create LLM provider based on configuration."""
    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            raise ValidationError("OPENAI_API_KEY is required for OpenAI provider")
        return OpenAIProvider(settings)
    if settings.llm_provider == "anthropic":
        if not settings.anthropic_api_key:
            raise ValidationError("ANTHROPIC_API_KEY is required for Anthropic provider")
        return AnthropicProvider(settings)
    raise ValidationError(f"Unsupported LLM provider: {settings.llm_provider}")
