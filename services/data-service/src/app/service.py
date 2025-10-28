from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.api.v1.routers.data_router import data_repository, data_router
from app.data_sources.repositories.data_repository import populate_repository


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]: # noqa: ARG001
    """При запуске приложения заполняем БД данными для тестирования"""
    await populate_repository(data_repository)
    yield

app = FastAPI(
    title='Data service',
    lifespan=lifespan
)


@app.get('/')
async def home_page() -> RedirectResponse:
    """Перенаправление с корневого маршрута на страницу Swagger-документации (/docs)."""
    return RedirectResponse(url='/docs')


app.include_router(data_router)
