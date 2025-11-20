from asyncio import TaskGroup
from http import HTTPStatus

from common.core.metrics import app_ready_status
from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.v1.routers.depends import get_consumer, get_data_service
from app.external.kafka.scoring_consumer import ScoringServiceConsumer
from app.services.data_service import DataService

health_router = APIRouter(prefix='/health', tags=['health'])

@health_router.get('/live')
async def live() -> Response:
    """
    Liveness check — жив ли процесс FastAPI.
    Возвращает 200 OK, если приложение запущено.
    """
    return Response(status_code=HTTPStatus.OK)


@health_router.get('/ready')
async def ready(
    service: DataService = Depends(get_data_service),
    consumer: ScoringServiceConsumer = Depends(get_consumer),
) -> Response:
    """
    Readiness check — проверяет готовность сервиса.
    Проверяет:
      - доступность PostgreSQL через DataService
      - доступность Kafka
    """
    repo = service.data_repository

    async def check_db() -> None:
        """Проверяет подключение к Postgres."""
        try:
            await repo.check_connection() # type: ignore[attr-defined]
        except Exception as e:
            raise ConnectionError(f'PostgreSQL недоступен: {e}') from e

    async def check_consumer() -> None:
        """Проверяет соединение с Kafka."""
        status = await consumer.is_connected()
        if not status:
            raise ConnectionError('Kafka недоступна')

    try:
        async with TaskGroup() as tg:
            _ = tg.create_task(check_db())
            _ = tg.create_task(check_consumer())
    except* Exception as eg:
        errors = '; '.join(str(e) for e in eg.exceptions)

        app_ready_status.set(0)

        raise HTTPException(
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            detail=f'Сервис не готов: {errors}'
        ) from None

    app_ready_status.set(1)

    return Response(status_code=HTTPStatus.OK)
