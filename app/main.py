from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401
from app.api.oauth import router as oauth_router
from app.api.youtube import router as youtube_router
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import engine

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(oauth_router)
app.include_router(youtube_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
