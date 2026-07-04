"""API health endpoint tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "app_name" in data
    assert "version" in data


@pytest.mark.asyncio
async def test_config_endpoint(client: AsyncClient) -> None:
    response = await client.get("/config")
    assert response.status_code == 200
    data = response.json()
    assert "model_name" in data
    assert "allowed_document_extensions" in data


@pytest.mark.asyncio
async def test_metrics_endpoint(client: AsyncClient) -> None:
    response = await client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "total_chats" in data
    assert "indexed_documents" in data
