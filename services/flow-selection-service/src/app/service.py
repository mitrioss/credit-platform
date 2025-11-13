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
from fastapi import FastAPI

from app.api.v1.routers.health import health_router
from app.api.v1.routers.product import product_router
from app.clients.data_service_client import DataServiceClient
from app.config.config import Config
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.external.redis.client import RedisClient
from app.services.product_service import ProductService


class State(TypedDict):
    product_service: ProductService

@asynccontextmanager
async def lifespan(
    app: FastAPI,  #noqa: ARG001
    config: Config
) -> AsyncGenerator[dict[str, object], None]:
    async with httpx.AsyncClient(timeout=httpx.Timeout(config.api.timeout)) as session:
        data_service_client = DataServiceClient(
            base_url=config.api.data_service_url,
            timeout=config.api.timeout,
            retries=config.api.retries,
            retry_delay=config.api.retry_delay,
            session=session
        )

        redis = RedisClient(
            host=config.redis.host,
            port=config.redis.port,
            ttl=config.redis.ttl,
            prefix=config.redis.prefix,
        )

        await redis.connect()

        data_service_repository = DataServiceRepository(
            data_service_client=data_service_client,
        )

        product_service = ProductService(
            repository=data_service_repository,
            cache=redis
        )

        yield {
            'product_service': product_service,
        }

        await redis.disconnect()

def create_app(config: Config) -> FastAPI:
    partial_lifespan = partial(lifespan, config=config)
    app = FastAPI(
        title=config.app.title,
        version=config.app.version,
        debug=config.app.debug,
        lifespan=partial_lifespan,
    )

    app.include_router(product_router)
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
