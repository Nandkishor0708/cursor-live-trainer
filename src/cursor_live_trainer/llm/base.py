"""LLM provider protocol."""

from collections.abc import AsyncIterator
from typing import Protocol


class LLMProvider(Protocol):
    """Abstract interface for LLM providers."""

    async def generate(self, system_prompt: str, user_prompt: str) -> str: ...

    async def stream(self, system_prompt: str, user_prompt: str) -> AsyncIterator[str]: ...
