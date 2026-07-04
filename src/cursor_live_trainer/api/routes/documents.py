"""Document management API routes."""

from fastapi import APIRouter, Depends, File, Form, UploadFile

from cursor_live_trainer.api.deps import (
    get_document_processing_service,
    get_document_repository,
    get_indexing_service,
)
from cursor_live_trainer.repositories import DocumentRepository
from cursor_live_trainer.schemas import (
    DeleteResponse,
    DocumentResponse,
    DocumentUploadResponse,
    IndexingResponse,
    ReindexResponse,
)
from cursor_live_trainer.services import DocumentProcessingService, IndexingService

router = APIRouter(tags=["documents"])


@router.post("/upload-document", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    display_name: str | None = Form(default=None),
    module: str | None = Form(default=None),
    trainer: str | None = Form(default=None),
    document_service: DocumentProcessingService = Depends(get_document_processing_service),
) -> DocumentUploadResponse:
    return await document_service.upload_document(file, display_name, module, trainer)


@router.post("/index-documents", response_model=IndexingResponse)
async def index_documents(
    indexing_service: IndexingService = Depends(get_indexing_service),
) -> IndexingResponse:
    return await indexing_service.index_pending_documents()


@router.get("/documents", response_model=list[DocumentResponse])
async def list_documents(
    document_repo: DocumentRepository = Depends(get_document_repository),
) -> list[DocumentResponse]:
    return await document_repo.list_all()


@router.delete("/documents/{document_id}", response_model=DeleteResponse)
async def delete_document(
    document_id: str,
    indexing_service: IndexingService = Depends(get_indexing_service),
) -> DeleteResponse:
    deleted = await indexing_service.delete_document(document_id)
    return DeleteResponse(
        success=deleted,
        message="Document deleted" if deleted else "Document not found",
    )


@router.post("/reindex", response_model=ReindexResponse)
async def reindex(
    indexing_service: IndexingService = Depends(get_indexing_service),
) -> ReindexResponse:
    return await indexing_service.reindex_all()
