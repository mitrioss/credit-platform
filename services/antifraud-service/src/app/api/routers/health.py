from asyncio import TaskGroup
from http import HTTPStatus
from typing import cast

from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.depends import get_antifraud_service, get_attempts_service
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.services.antifraud_service import AntifraudService
from app.services.attempts_service import AttemptsService

health_router = APIRouter(prefix='/health', tags=['health'])

@health_router.get('/live')
def live() -> Response:
    """
    Liveness check — проверяет, жив ли процесс FastAPI.
    Возвращает 200 OK, если приложение запущено (не проверяет зависимости).
    """

    return Response(status_code=HTTPStatus.OK)

@health_router.get('/ready')
async def ready(
    antifraud_service: AntifraudService = Depends(get_antifraud_service),
    attempts_service: AttemptsService = Depends(get_attempts_service),
) -> Response:
    """
    Readiness check — проверяет, готов ли сервис к обработке запросов.
    Выполняет:
      - Подключение к data-service
      - Проверку соединения с Redis
    Возвращает:
      200 OK — если проверки прошли успешно,
      503 Service Unavailable — если любая из них не удалась.
    """

    repo = cast(DataServiceRepository, antifraud_service.repository)
    data_client = repo.client
    cache = attempts_service.cache

    async def check_cache() -> None:
        if not await cache.is_connected():
            raise ConnectionError('Redis is unavailable')

    try:
        async with TaskGroup() as tg:
            _ = tg.create_task(data_client.get('health/live'))
            _ = tg.create_task(check_cache())
    except* Exception as eg:
        errors = '; '.join(str(e) for e in eg.exceptions)
        raise HTTPException(
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            detail=f'Service is not ready: {errors}'
        ) from None

    return Response(status_code=HTTPStatus.OK)
