import argparse
import logging
import os
import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import partial
from typing import TypedDict

import uvicorn
from fastapi import FastAPI

from app.api.v1.routers.data import data_router
from app.api.v1.routers.health import health_router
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

@asynccontextmanager
async def lifespan(
    app: FastAPI, # noqa: ARG001
    config: Config
) -> AsyncGenerator[dict[str, object], None]:
    """
    При запуске приложения проверяем какую БД использовать,
    заполняем БД данными для тестирования и запускаем консюмера
    """
    data_repository: UserRepositoryProtocol
    product_repository: ProductRepositoryProtocol
    _, session_maker = create_engine_and_session(config)
    data_repository = PostgresRepository(session_maker)
    product_repository = ProductRepository(session_maker)
    if config.app.debug:
        await populate_repository(data_repository)
        await populate_products(session_maker)

    data_service = DataService(data_repository=data_repository)
    product_service = ProductService(product_repository=product_repository)

    kafka_config = KafkaConfig(
            host=config.kafka.host,
            port=config.kafka.port,
            session_timeout_ms=config.kafka.session_timeout_ms,
            retry_timeout_ms=config.kafka.retry_timeout_ms,
            topic=config.kafka.topic,
            group_id=config.kafka.group_id
    )
    consumer = ScoringServiceConsumer(kafka_config, data_service)
    await consumer.start()

    yield {
        'data_service': data_service,
        'product_service': product_service,
        'consumer': consumer
    }

    await consumer.stop()

def create_app(config: Config) -> FastAPI:
    partial_lifespan = partial(lifespan, config=config)
    app = FastAPI(
        title=config.app.title,
        version=config.app.version,
        debug=config.app.debug,
        lifespan=partial_lifespan,
    )

    app.include_router(data_router)
    app.include_router(health_router)

    return app

def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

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
        access_log=True,
        log_config=None,
    )

if __name__ == '__main__':
    main()
