from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from motor.motor_asyncio import AsyncIOMotorClient

from .config import get_settings
from .errors import install_error_handlers
from .routers import auth, blog


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    client = AsyncIOMotorClient(settings.mongodb_uri)
    app.state.mongo_client = client
    app.state.database = client[settings.mongodb_database]
    await app.state.database.users.create_index("email", unique=True)
    await app.state.database.users.create_index("username", unique=True)
    await app.state.database.blogs.create_index("slug", unique=True)
    yield
    client.close()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Blogist API", version="1.0.0", lifespan=lifespan)

    @app.middleware("http")
    async def canonical_local_page(request: Request, call_next):
        """Redirect only the old localhost webpage, never API or asset requests."""
        host = request.headers.get("host", "").lower()
        if host.startswith("localhost:8080") and not request.url.path.startswith(("/api/", "/assets/")):
            target = request.url.replace(hostname="127.0.0.1")
            return RedirectResponse(str(target), status_code=307, headers={"Cache-Control": "no-store"})
        return await call_next(request)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(blog.router, prefix="/api/v1")
    install_error_handlers(app)

    dist = Path(__file__).resolve().parents[1] / "dist"
    if dist.is_dir():
        assets = dist / "assets"
        if assets.is_dir():
            app.mount("/assets", StaticFiles(directory=assets), name="assets")

        @app.get("/{path:path}", include_in_schema=False)
        async def frontend(path: str) -> FileResponse:
            candidate = (dist / path).resolve()
            if candidate.is_file() and dist.resolve() in candidate.parents:
                return FileResponse(candidate)
            return FileResponse(
                dist / "index.html",
                headers={
                    "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
                    "Pragma": "no-cache",
                    "Expires": "0",
                },
            )
    else:
        @app.get("/", include_in_schema=False)
        async def root() -> dict[str, str]:
            return {"message": "Blogist API"}
    return app


app = create_app()
