import argparse
import logging
import os
import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import partial
from typing import TypedDict

import uvicorn
from common.core.logging import setup_logging
from common.core.metrics import init_service_metrics, shutdown_service_metrics
from common.core.tracing import (
    instrument_fastapi,
    instrument_kafka,
    setup_tracing,
)
from common.middleware.metrics import metrics_middleware
from fastapi import FastAPI

from app.api.routers.health import health_router
from app.api.routers.metrics import metric_router
from app.api.v1.routers.data import data_router
from app.api.v1.routers.products import product_router
from app.api.v1.routers.profile_snapshot import snapshot_router
from app.config_schema import Config, KafkaConfig
from app.data_sources.repositories.populate_repository import (
    populate_products,
    populate_repository,
)
from app.data_sources.repositories.product_repository import ProductRepository
from app.data_sources.repositories.profile_snapshot_repository import (
    ProfileSnapshotRepository,
)
from app.data_sources.repositories.user_repository import PostgresRepository
from app.external.kafka.scoring_consumer import ScoringServiceConsumer
from app.external.postgres.session import create_engine_and_session
from app.services.data_service import DataService
from app.services.product_service import ProductService
from app.services.profile_snapshot_service import ProfileSnapshotService


class State(TypedDict):
    data_service: DataService
    product_service: ProductService
    consumer: ScoringServiceConsumer
    profile_snapshot_service: ProfileSnapshotService


def setup_observability(config: Config) -> None:
    """
    Инициализирует OpenTelemetry (трейсинг и метрики).
    """
    service_name = config.app.title
    service_version = config.app.version

    setup_tracing(service_name, config.monitoring.jaeger.enabled)
    init_service_metrics(service_name, service_version)


async def setup_consumer(
    config: Config, data_service: DataService
) -> ScoringServiceConsumer:
    """
    Инициализирует Kafka консюмер.
    """
    kafka_config = KafkaConfig(
        host=config.kafka.host,
        port=config.kafka.port,
        session_timeout_ms=config.kafka.session_timeout_ms,
        retry_timeout_ms=config.kafka.retry_timeout_ms,
        topic=config.kafka.topic,
        group_id=config.kafka.group_id,
    )
    consumer = ScoringServiceConsumer(kafka_config, data_service)
    await consumer.start()
    return consumer


@asynccontextmanager
async def lifespan(
    app: FastAPI, # noqa: ARG001
    config: Config
) -> AsyncGenerator[dict[str, object], None]:
    """
    Жизненный цикл приложения: инициализация сервисов и ресурсов при старте,
    очистка при остановке.
    """
    logger = logging.getLogger(__name__)

    service_name = config.app.title
    logger.info(f'Запуск сервиса {service_name}')

    setup_observability(config)

    engine, session_maker = create_engine_and_session(config)
    data_repository = PostgresRepository(session_maker)
    product_repository = ProductRepository(session_maker)
    profile_snapshot_repository = ProfileSnapshotRepository(session_maker)

    product_service = ProductService(product_repository=product_repository)
    profile_snapshot_service = ProfileSnapshotService(profile_snapshot_repository)
    data_service = DataService(data_repository, profile_snapshot_service)

    if config.app.debug:
        await populate_products(session_maker)
        await populate_repository(data_repository, profile_snapshot_service)

    consumer = await setup_consumer(config, data_service)

    yield {
        'data_service': data_service,
        'product_service': product_service,
        'consumer': consumer,
        'profile_snapshot_service': profile_snapshot_service,
    }

    await consumer.stop()
    await engine.dispose()
    shutdown_service_metrics()
    logger.info(f'Остановка сервиса {service_name}')

def create_app(config: Config) -> FastAPI:
    setup_logging(config.monitoring.logging)

    partial_lifespan = partial(lifespan, config=config)
    app = FastAPI(
        title=config.app.title,
        version=config.app.version,
        debug=config.app.debug,
        lifespan=partial_lifespan,
    )

    if config.monitoring.jaeger.enabled:
        instrument_fastapi(app)
        instrument_kafka()

    @app.middleware('http')
    async def add_metrics(request, call_next): # type: ignore[no-untyped-def]
        return await metrics_middleware(request, call_next, config.app.title)

    app.include_router(data_router)
    app.include_router(product_router)
    app.include_router(snapshot_router)

    app.include_router(health_router)
    app.include_router(metric_router)

    return app

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '-c', '--config',
        type=str,
        required=False,
        help='Path to configuration file',
    )
    options, _ = parser.parse_known_args(sys.argv[1:])

    config_file = options.config or os.getenv('CONFIG_FILE')
    if not config_file:
        raise RuntimeError('Either --config or CONFIG_FILE env variable must be set')

    config = Config.from_yaml(config_file)

    app = create_app(config)

    uvicorn.run(
        app,
        host=config.app.host,
        port=config.app.port,
        access_log=False,
        log_config=None,
    )

if __name__ == '__main__':
    main()
