from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, model, predict, records
from app.core.config import settings
from app.db.mongo import close_database, init_database


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_database()
    try:
        yield
    finally:
        close_database()


def create_app() -> FastAPI:
    fastapi_app = FastAPI(title=settings.app_name, lifespan=lifespan)

    fastapi_app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    fastapi_app.include_router(health.router, prefix="/api", tags=["health"])
    fastapi_app.include_router(model.router, prefix="/api", tags=["model"])
    fastapi_app.include_router(records.router, prefix="/api", tags=["records"])
    fastapi_app.include_router(predict.router, prefix="/api", tags=["predict"])
    return fastapi_app


app = create_app()

