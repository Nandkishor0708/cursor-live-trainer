"""OpenAI LLM provider."""

from collections.abc import AsyncIterator

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from cursor_live_trainer.config import Settings


class OpenAIProvider:
    """OpenAI chat completion provider."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = ChatOpenAI(
            api_key=settings.openai_api_key or None,
            model=settings.model_name,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
            streaming=True,
        )

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
        response = await self._client.ainvoke(messages)
        content = response.content
        return content if isinstance(content, str) else str(content)

    async def stream(self, system_prompt: str, user_prompt: str) -> AsyncIterator[str]:
        messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
        async for chunk in self._client.astream(messages):
            if chunk.content:
                yield chunk.content if isinstance(chunk.content, str) else str(chunk.content)
