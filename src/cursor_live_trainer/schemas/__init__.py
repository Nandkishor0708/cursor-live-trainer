"""Pydantic request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "healthy"
    app_name: str
    version: str


class ConfigResponse(BaseModel):
    app_name: str
    version: str
    model_name: str
    embedding_model: str
    llm_provider: str
    chunk_size: int
    chunk_overlap: int
    top_k: int
    similarity_threshold: float
    temperature: float
    max_tokens: int
    allowed_document_extensions: list[str]


class MetricsResponse(BaseModel):
    total_requests: int = 0
    total_chats: int = 0
    indexed_documents: int = 0
    pending_documents: int = 0


class SourceCitation(BaseModel):
    document_id: str
    document_name: str
    module: str | None = None
    trainer: str | None = None
    section_heading: str | None = None
    paragraph_index: int | None = None
    chunk_id: str
    excerpt: str
    content: str = ""
    relevance_score: float


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000)
    conversation_id: str | None = None
    stream: bool = True


class ChatResponse(BaseModel):
    conversation_id: str
    message: str
    sources: list[SourceCitation] = Field(default_factory=list)
    confidence: float | None = None
    follow_up_questions: list[str] = Field(default_factory=list)


class ConversationSummary(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0


class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    sources: list[SourceCitation] = Field(default_factory=list)
    confidence: float | None = None
    created_at: datetime


class ConversationDetail(BaseModel):
    id: str
    title: str
    messages: list[MessageResponse]
    created_at: datetime
    updated_at: datetime


class DocumentResponse(BaseModel):
    id: str
    filename: str
    display_name: str
    module: str | None = None
    trainer: str | None = None
    status: str
    file_path: str | None = None
    created_at: datetime
    indexed_at: datetime | None = None
    error_message: str | None = None


class DocumentUploadResponse(BaseModel):
    id: str
    filename: str
    display_name: str
    status: str
    message: str


class IndexingFailure(BaseModel):
    document_id: str
    display_name: str
    error: str


class IndexingResponse(BaseModel):
    indexed_count: int
    failed_count: int
    message: str
    failures: list[IndexingFailure] = Field(default_factory=list)


class ReindexResponse(BaseModel):
    reindexed_documents: int
    message: str


class DeleteResponse(BaseModel):
    success: bool
    message: str


class TranscriptSection(BaseModel):
    paragraph_index: int
    heading: str | None = None
    text: str


class DocumentChunk(BaseModel):
    chunk_id: str
    text: str
    document_id: str
    document_name: str
    module: str | None = None
    trainer: str | None = None
    section_heading: str | None = None
    paragraph_index: int | None = None
    source_file: str
