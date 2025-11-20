from http import HTTPStatus
from typing import cast

from common.core.metrics import app_ready_status
from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.v1.routers.depends import get_product_service
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.services.product_service import ProductService

health_router = APIRouter(prefix='/health', tags=['health'])


@health_router.get('/live')
async def live() -> Response:
    """
    Liveness check — проверяет, жив ли процесс FastAPI.
    Возвращает 200 OK, если приложение запущено (не проверяет зависимости).
    """
    return Response(status_code=HTTPStatus.OK)

@health_router.get('/ready')
async def ready(service: ProductService = Depends(get_product_service)) -> Response:
    """
    Readiness check — проверяет готовность сервиса.
    Проверяет, что data-service отвечает на /health/live.
    """
    repo = cast(DataServiceRepository, service.repository)
    data_client = repo.client

    try:
        await data_client.get('health/live')
    except Exception as e:
        app_ready_status.set(1)

        raise HTTPException(
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            detail=f'Сервис не готов: {e}'
        ) from None

    app_ready_status.set(1)

    return Response(status_code=HTTPStatus.OK)
