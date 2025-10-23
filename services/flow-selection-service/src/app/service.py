import argparse
import logging
import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import partial
from typing import TypedDict

import httpx
import uvicorn
from fastapi import FastAPI

from app.api.v1.routers.product import product_router
from app.clients.data_service_client import DataServiceClient
from app.config.config import Config
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.data_sources.repositories.default_products import (
    PIONEER_DEFAULT_PRODUCTS,
    REPEATER_DEFAULT_PRODUCTS,
)
from app.services.product_service import ProductService


class State(TypedDict):
    data_service_client: DataServiceClient
    data_service_repository: DataServiceRepository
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

        data_service_repository = DataServiceRepository(
            data_service_client=data_service_client,
            pioneer_products=PIONEER_DEFAULT_PRODUCTS,
            repeater_products=REPEATER_DEFAULT_PRODUCTS,
        )

        product_service = ProductService(repository=data_service_repository)

        yield {
            'data_service_client': data_service_client,
            'data_service_repository': data_service_repository,
            'product_service': product_service,
        }

def create_app(config: Config) -> FastAPI:
    partial_lifespan = partial(lifespan, config=config)
    app = FastAPI(
        title=config.app.title,
        version=config.app.version,
        debug=config.app.debug,
        lifespan=partial_lifespan,
    )

    app.include_router(product_router)

    return app

def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    parser = argparse.ArgumentParser()
    parser .add_argument(
        '-c',
        '--config',
        type=str,
        required=True,
        help='Path to configuration file',
    )
    options, _ = parser.parse_known_args(sys.argv[1:])

    config = Config.from_yaml(options.config)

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
