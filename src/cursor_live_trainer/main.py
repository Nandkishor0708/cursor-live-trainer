"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from cursor_live_trainer.api import api_router
from cursor_live_trainer.config import get_settings
from cursor_live_trainer.exceptions import register_exception_handlers
from cursor_live_trainer.logging import setup_logging
from cursor_live_trainer.middleware import RequestLoggingMiddleware, setup_cors
from cursor_live_trainer.repositories import init_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    settings = get_settings()
    settings.ensure_directories()
    await init_database()
    yield


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="RAG chatbot for Cursor IDE training transcripts",
        lifespan=lifespan,
    )

    register_exception_handlers(app)
    setup_cors(app)
    app.add_middleware(RequestLoggingMiddleware)
    app.include_router(api_router)

    static_dir = Path("static")
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    return app


app = create_app()


def run() -> None:
    """Run the application with Uvicorn."""
    settings = get_settings()
    uvicorn.run(
        "cursor_live_trainer.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )


if __name__ == "__main__":
    run()
