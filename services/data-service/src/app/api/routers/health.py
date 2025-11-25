from asyncio import TaskGroup
from http import HTTPStatus

from common.core.metrics import app_ready_status
from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.depends import get_consumer, get_data_service
from app.external.kafka.scoring_consumer import ScoringServiceConsumer
from app.services.data_service import DataService

health_router = APIRouter(prefix='/health', tags=['health'])


@health_router.get('/live')
async def live() -> Response:
    """
    Liveness check — показывает, что процесс FastAPI активен.

    Возвращает:
        Response: HTTP 200 OK, если приложение живо.
    """

    return Response(status_code=HTTPStatus.OK)


@health_router.get('/ready')
async def ready(
    service: DataService = Depends(get_data_service),
    consumer: ScoringServiceConsumer = Depends(get_consumer),
) -> Response:
    """
    Readiness check — проверяет готовность сервиса к работе.

    Проверяются:
      - доступность PostgreSQL через репозиторий DataService
      - доступность Kafka через ScoringServiceConsumer

    Если один из компонентов недоступен, возвращается 503 Service Unavailable.
    """

    repo = service.data_repository

    async def check_db() -> None:
        """
        Проверяет доступность PostgreSQL.

        Raises:
            ConnectionError: если база данных недоступна.
        """

        try:
            await repo.check_connection()
        except Exception as e:
            raise ConnectionError(f'PostgreSQL is unavailable: {e}') from e

    async def check_consumer() -> None:
        """
        Проверяет доступность Kafka.

        Raises:
            ConnectionError: если Kafka недоступна.
        """

        status = await consumer.is_connected()
        if not status:
            raise ConnectionError('Kafka is unavailable')

    try:
        async with TaskGroup() as tg:
            tg.create_task(check_db())
            tg.create_task(check_consumer())

    except* Exception as eg:
        errors = '; '.join(str(e) for e in eg.exceptions)
        app_ready_status.set(0)

        raise HTTPException(
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            detail=f'Service not ready: {errors}',
        ) from None

    app_ready_status.set(1)
    return Response(status_code=HTTPStatus.OK)
