"""Health check routes."""

from fastapi import APIRouter, Depends

from cursor_live_trainer.api.deps import get_document_repository, get_metrics_repository
from cursor_live_trainer.config import Settings, get_settings
from cursor_live_trainer.models import DocumentStatus
from cursor_live_trainer.repositories import DocumentRepository, MetricsRepository
from cursor_live_trainer.schemas import ConfigResponse, HealthResponse, MetricsResponse

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse)
async def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(
        status="healthy",
        app_name=settings.app_name,
        version=settings.app_version,
    )


@router.get("/config", response_model=ConfigResponse)
async def get_config(settings: Settings = Depends(get_settings)) -> ConfigResponse:
    return ConfigResponse(
        app_name=settings.app_name,
        version=settings.app_version,
        model_name=settings.model_name,
        embedding_model=settings.embedding_model,
        llm_provider=settings.llm_provider,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        top_k=settings.top_k,
        similarity_threshold=settings.similarity_threshold,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        allowed_document_extensions=settings.allowed_extensions_list,
    )


@router.get("/metrics", response_model=MetricsResponse)
async def get_metrics(
    metrics_repo: MetricsRepository = Depends(get_metrics_repository),
    document_repo: DocumentRepository = Depends(get_document_repository),
) -> MetricsResponse:
    return MetricsResponse(
        total_requests=await metrics_repo.get("total_requests"),
        total_chats=await metrics_repo.get("total_chats"),
        indexed_documents=await document_repo.count_by_status(DocumentStatus.INDEXED.value),
        pending_documents=await document_repo.count_by_status(DocumentStatus.PENDING.value),
    )
