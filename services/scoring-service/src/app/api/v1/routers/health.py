from asyncio import TaskGroup
from http import HTTPStatus
from typing import cast

from common.core.metrics import app_ready_status
from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.v1.routers.depends import get_scoring_service
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.services.scoring_service import ScoringService

health_router = APIRouter(prefix='/health', tags=['health'])

@health_router.get('/live')
async def live() -> Response:
    """
    Liveness check — проверяет, жив ли процесс FastAPI.
    Возвращает 200 OK, если приложение запущено (не проверяет зависимости).
    """
    return Response(status_code=HTTPStatus.OK)

@health_router.get('/ready')
async def ready(service: ScoringService = Depends(get_scoring_service)) -> Response:
    """
    Readiness check — проверяет, готов ли сервис к обработке запросов.
    Выполняет:
      - Подключение к data-service
      - Проверку соединения с Kafka
    Возвращает:
      200 OK — если проверки прошли успешно,
      503 Service Unavailable — если любая из них не удалась.
    """
    repo = cast(DataServiceRepository, service.repository)
    data_client = repo.client
    producer = service.producer

    async def check_producer() -> None:
        if not await producer.is_connected():
            raise ConnectionError('Kafka недоступна')

    try:
        async with TaskGroup() as tg:
            _ = tg.create_task(data_client.get('health/live'))
            _ = tg.create_task(check_producer())
    except* Exception as eg:
        errors = '; '.join(str(e) for e in eg.exceptions)

        app_ready_status.set(0)

        raise HTTPException(
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            detail=f'Сервис не готов: {errors}'
        ) from None

    app_ready_status.set(1)

    return Response(status_code=HTTPStatus.OK)
