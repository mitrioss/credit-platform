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
    instrument_sqlalchemy,
    setup_tracing,
)
from common.middleware.metrics import metrics_middleware
from fastapi import FastAPI

from app.api.v1.routers.data import data_router
from app.api.v1.routers.health import health_router
from app.api.v1.routers.metrics import metric_router
from app.config.config import Config, KafkaConfig
from app.data_sources.protocols.data_repository import UserRepositoryProtocol
from app.data_sources.protocols.product_repository import (
    ProductRepositoryProtocol,
)
from app.data_sources.repositories.populate_repository import (
    populate_products,
    populate_repository,
)
from app.data_sources.repositories.postgres_repository import PostgresRepository
from app.data_sources.repositories.product_repository import ProductRepository
from app.data_sources.session import create_engine_and_session
from app.external.kafka.scoring_consumer import ScoringServiceConsumer
from app.services.data_service import DataService
from app.services.product_service import ProductService


class State(TypedDict):
    data_service: DataService
    product_service: ProductService
    consumer: ScoringServiceConsumer


def setup_observability(config: Config) -> None:
    """
    Инициализирует OpenTelemetry (трейсинг и метрики).
    """
    service_name = config.app.title
    service_version = config.app.version

    setup_tracing(service_name, config.monitoring.jaeger.enabled)
    init_service_metrics(service_name, service_version)


async def setup_repositories(
    config: Config,
) -> tuple[UserRepositoryProtocol, ProductRepositoryProtocol]:
    """
    Инициализирует репозитории и может заполнить их тестовыми данными.
    """
    engine, session_maker = create_engine_and_session(config)
    data_repository = PostgresRepository(session_maker)
    product_repository = ProductRepository(session_maker)

    instrument_sqlalchemy(engine)

    if config.app.debug:
        await populate_repository(data_repository)
        await populate_products(session_maker)

    return data_repository, product_repository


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

    data_repository, product_repository = await setup_repositories(config)

    data_service = DataService(data_repository=data_repository)
    product_service = ProductService(product_repository=product_repository)

    consumer = await setup_consumer(config, data_service)

    yield {
        'data_service': data_service,
        'product_service': product_service,
        'consumer': consumer,
    }

    await consumer.stop()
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

    instrument_fastapi(app)
    instrument_kafka()

    @app.middleware('http')
    async def add_metrics(request, call_next): # type: ignore[no-untyped-def]
        return await metrics_middleware(request, call_next, config.app.title)

    app.include_router(data_router)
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
