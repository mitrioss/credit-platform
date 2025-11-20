import argparse
import logging
import os
import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import partial
from typing import TypedDict

import httpx
import uvicorn
from common.core.logging import setup_logging
from common.core.metrics import init_service_metrics, shutdown_service_metrics
from common.core.tracing import (
    instrument_fastapi,
    instrument_httpx,
    instrument_redis,
    setup_tracing,
)
from common.middleware.metrics import metrics_middleware
from fastapi import FastAPI

from app.api.v1.routers.health import health_router
from app.api.v1.routers.metrics import metric_router
from app.api.v1.routers.product import product_router
from app.clients.data_service_client import DataServiceClient
from app.config.config import Config
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.external.redis.client import RedisClient
from app.services.product_service import ProductService


class State(TypedDict):
    product_service: ProductService


def setup_observability(config: Config) -> None:
    """
    Инициализирует OpenTelemetry (трейсинг и метрики).
    """
    service_name = config.app.title
    service_version = config.app.version

    setup_tracing(service_name, config.monitoring.jaeger.enabled)
    init_service_metrics(service_name, service_version)


async def setup_data_service_client(
    config: Config, session: httpx.AsyncClient
) -> DataServiceClient:
    """
    Инициализирует клиент для data-service.
    """
    return DataServiceClient(
        base_url=config.api.data_service_url,
        timeout=config.api.timeout,
        retries=config.api.retries,
        retry_delay=config.api.retry_delay,
        session=session,
    )


async def setup_redis(config: Config) -> RedisClient:
    """
    Инициализирует Redis клиент и подключается.
    """
    redis = RedisClient(
        host=config.redis.host,
        port=config.redis.port,
        ttl=config.redis.ttl,
        prefix=config.redis.prefix,
    )
    await redis.connect()
    return redis


async def setup_product_service(
    data_service_client: DataServiceClient, redis: RedisClient
) -> ProductService:
    """
    Инициализирует сервис продуктов.
    """
    data_service_repository = DataServiceRepository(
        data_service_client=data_service_client,
    )

    return ProductService(repository=data_service_repository, cache=redis)


@asynccontextmanager
async def lifespan(
    app: FastAPI,  # noqa: ARG001
    config: Config
) -> AsyncGenerator[dict[str, object], None]:
    logger = logging.getLogger(__name__)

    service_name = config.app.title
    logger.info(f'Запуск сервиса {service_name}')

    setup_observability(config)

    async with httpx.AsyncClient(timeout=httpx.Timeout(config.api.timeout)) as session:
        data_service_client = await setup_data_service_client(config, session)

        redis = await setup_redis(config)

        product_service = await setup_product_service(data_service_client, redis)

        yield {
            'product_service': product_service,
        }

        await redis.disconnect()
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
    instrument_httpx()
    instrument_redis()

    @app.middleware('http')
    async def add_metrics(request, call_next): # type: ignore[no-untyped-def]
        return await metrics_middleware(request, call_next, config.app.title)

    app.include_router(product_router)
    app.include_router(health_router)
    app.include_router(metric_router)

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
        raise RuntimeError('CONFIG_FILE env var or --config argument is required')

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
