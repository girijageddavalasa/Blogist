import pytest
from httpx import ASGITransport, AsyncClient
from mongomock_motor import AsyncMongoMockClient

from app.config import get_settings
from app.database import get_database
from app.main import create_app


@pytest.fixture
async def client():
    database = AsyncMongoMockClient().channel_test
    app = create_app()
    app.dependency_overrides[get_database] = lambda: database
    settings = get_settings()
    settings.secret = "test-secret"
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as test_client:
        yield test_client
