"""API router aggregation."""

from fastapi import APIRouter

from cursor_live_trainer.api.routes import chat, documents, health, pages

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(chat.router)
api_router.include_router(documents.router)
api_router.include_router(pages.router)
