import pytest
from httpx import AsyncClient
from src.main import app

@pytest.mark.asyncio
async def test_search_empty_query():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/v1/search?query=")
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_delete_non_existent_document():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.delete("/api/v1/document/999999")
    assert response.status_code == 404
