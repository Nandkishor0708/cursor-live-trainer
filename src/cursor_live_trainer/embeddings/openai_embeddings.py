"""OpenAI embedding service."""

from langchain_openai import OpenAIEmbeddings

from cursor_live_trainer.config import Settings
from cursor_live_trainer.exceptions import ValidationError


class EmbeddingService:
    """Generate embeddings using OpenAI."""

    def __init__(self, settings: Settings) -> None:
        if not settings.openai_api_key:
            raise ValidationError("OPENAI_API_KEY is required for embeddings")
        self._embeddings = OpenAIEmbeddings(
            api_key=settings.openai_api_key,
            model=settings.embedding_model,
        )

    async def embed_query(self, text: str) -> list[float]:
        return await self._embeddings.aembed_query(text)

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return await self._embeddings.aembed_documents(texts)
