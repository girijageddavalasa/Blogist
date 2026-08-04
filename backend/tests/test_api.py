import pytest


pytestmark = pytest.mark.asyncio

USER = {"email": "writer@example.com", "username": "writer", "password": "secret"}
BLOG = {"title": "Async FastAPI", "description": "A migration test", "body": "# Hello", "status": "public"}


async def test_auth_lifecycle(client):
    response = await client.post("/api/v1/auth/register", json=USER)
    assert response.status_code == 201
    assert response.json()["email"] == USER["email"]
    assert "password" not in response.json()
    assert "CHANNEL_TOKEN" in client.cookies
    assert (await client.get("/api/v1/auth/me")).status_code == 200
    assert (await client.get("/api/v1/auth/logout")).json() == {"message": "Logged out Successfully"}


async def test_blog_crud_and_contract(client):
    await client.post("/api/v1/auth/register", json=USER)
    created = await client.post("/api/v1/blog/create", json=BLOG)
    assert created.status_code == 201
    assert created.json()["slug"] == "async-fastapi"
    listing = (await client.get("/api/v1/blog?page=1&limit=5")).json()
    assert listing["totalPages"] == 1
    assert listing["blogs"][0]["author"]["username"] == USER["username"]
    fetched = await client.get("/api/v1/blog/async-fastapi")
    assert fetched.json()["title"] == BLOG["title"]
    changed = {**BLOG, "description": "Updated"}
    assert (await client.put("/api/v1/blog/async-fastapi", json=changed)).status_code == 200
    assert (await client.delete("/api/v1/blog/async-fastapi")).status_code == 200
    assert (await client.get("/api/v1/blog/async-fastapi")).status_code == 404


async def test_mutations_require_auth(client):
    assert (await client.post("/api/v1/blog/create", json=BLOG)).status_code == 401
    assert (await client.put("/api/v1/blog/async-fastapi", json=BLOG)).status_code == 401
    assert (await client.delete("/api/v1/blog/async-fastapi")).status_code == 401
