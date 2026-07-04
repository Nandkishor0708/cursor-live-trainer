"""Pytest configuration and shared fixtures."""

import asyncio
from collections.abc import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from cursor_live_trainer.config import get_settings
from cursor_live_trainer.main import create_app
from cursor_live_trainer.models import Base


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_settings(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    chroma_path = tmp_path / "chroma"
    upload_path = tmp_path / "uploads"
    chroma_path.mkdir()
    upload_path.mkdir()

    monkeypatch.setenv("SQLITE_PATH", str(db_path))
    monkeypatch.setenv("VECTOR_DB_PATH", str(chroma_path))
    monkeypatch.setenv("UPLOAD_DIR", str(upload_path))
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    get_settings.cache_clear()
    settings = get_settings()
    return settings


@pytest_asyncio.fixture
async def db_session(test_settings) -> AsyncGenerator[AsyncSession, None]:
    engine = create_async_engine(test_settings.database_url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as session:
        yield session
    await engine.dispose()
    get_settings.cache_clear()


@pytest_asyncio.fixture
async def client(test_settings) -> AsyncGenerator[AsyncClient, None]:
    from cursor_live_trainer.repositories import init_database

    await init_database()
    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    get_settings.cache_clear()
