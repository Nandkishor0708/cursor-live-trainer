"""Repository interfaces."""

from typing import Protocol

from cursor_live_trainer.schemas import (
    ConversationDetail,
    ConversationSummary,
    DocumentResponse,
    MessageResponse,
)


class DocumentRepositoryProtocol(Protocol):
    async def create(
        self,
        filename: str,
        display_name: str,
        file_path: str,
        module: str | None = None,
        trainer: str | None = None,
    ) -> DocumentResponse: ...

    async def get_by_id(self, document_id: str) -> DocumentResponse | None: ...

    async def list_all(self) -> list[DocumentResponse]: ...

    async def update_status(
        self,
        document_id: str,
        status: str,
        error_message: str | None = None,
    ) -> None: ...

    async def mark_indexed(self, document_id: str) -> None: ...

    async def delete(self, document_id: str) -> bool: ...

    async def count_by_status(self, status: str) -> int: ...


class ConversationRepositoryProtocol(Protocol):
    async def create(self, title: str = "New Conversation") -> ConversationSummary: ...

    async def get_by_id(self, conversation_id: str) -> ConversationDetail | None: ...

    async def list_all(self) -> list[ConversationSummary]: ...

    async def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        sources_json: str | None = None,
        confidence: float | None = None,
    ) -> MessageResponse: ...

    async def delete(self, conversation_id: str) -> bool: ...

    async def delete_all(self) -> int: ...

    async def update_title(self, conversation_id: str, title: str) -> None: ...
