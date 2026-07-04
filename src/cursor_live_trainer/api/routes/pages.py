"""Jinja2 page routes."""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from cursor_live_trainer.config import Settings, get_settings

router = APIRouter(tags=["pages"])
templates = Jinja2Templates(directory="templates")


@router.get("/", response_class=HTMLResponse)
async def chat_page(request: Request, settings: Settings = Depends(get_settings)) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "chat.html",
        {"app_name": settings.app_name},
    )


@router.get("/videos/page", include_in_schema=False)
async def videos_page_redirect() -> RedirectResponse:
    """Legacy route from the video-based UI; redirects to transcripts page."""
    return RedirectResponse(url="/documents/page", status_code=307)


@router.get("/documents/page", response_class=HTMLResponse)
async def documents_page(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "documents.html",
        {"app_name": settings.app_name},
    )


@router.get("/settings/page", response_class=HTMLResponse)
async def settings_page(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "settings.html",
        {"app_name": settings.app_name},
    )
