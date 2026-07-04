"""API integration tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_documents_empty(client: AsyncClient) -> None:
    response = await client.get("/documents")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_chat_history_empty(client: AsyncClient) -> None:
    response = await client.get("/chat/history")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_chat_page_renders(client: AsyncClient) -> None:
    response = await client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert "Cursor" in response.text
    assert "New Chat" in response.text
    assert "Provide summary of session 10" in response.text


@pytest.mark.asyncio
async def test_create_conversation(client: AsyncClient) -> None:
    response = await client.post("/chat/conversations")
    assert response.status_code == 200
    body = response.json()
    assert body["id"]
    assert body["title"] == "New Conversation"


@pytest.mark.asyncio
async def test_delete_single_conversation(client: AsyncClient) -> None:
    create_response = await client.post("/chat/conversations")
    conversation_id = create_response.json()["id"]

    response = await client.delete(f"/chat/history?conversation_id={conversation_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True

    history = await client.get("/chat/history")
    assert all(item["id"] != conversation_id for item in history.json())


@pytest.mark.asyncio
async def test_delete_single_conversation_not_found(client: AsyncClient) -> None:
    response = await client.delete("/chat/history?conversation_id=missing-id")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is False
    assert "not found" in body["message"].lower()


@pytest.mark.asyncio
async def test_documents_page_renders(client: AsyncClient) -> None:
    response = await client.get("/documents/page")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert "Transcript" in response.text


@pytest.mark.asyncio
async def test_videos_page_redirects_to_documents(client: AsyncClient) -> None:
    response = await client.get("/videos/page", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/documents/page"
