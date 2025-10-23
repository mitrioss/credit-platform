import argparse
import logging
import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import partial
from typing import TypedDict

import uvicorn
from fastapi import FastAPI

from app.api.v1.routers.data import data_router
from app.config.config import Config
from app.data_sources.repositories.data_repository import (
    DataRepository,
    populate_repository,
)
from app.services.data_service import DataService


class State(TypedDict):
    repository: DataRepository
    data_service: DataService

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[dict[str, object], None]: # noqa: ARG001
    """При запуске приложения заполняем БД данными для тестирования"""
    data_repository = DataRepository()
    await populate_repository(data_repository)

    data_service = DataService(data_repository=data_repository)

    yield {
        'repository': data_repository,
        'data_service': data_service
    }

def create_app(config: Config) -> FastAPI:
    partial_lifespan = partial(lifespan)
    app = FastAPI(
        title=config.app.title,
        version=config.app.version,
        debug=config.app.debug,
        lifespan=partial_lifespan,
    )

    app.include_router(data_router)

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
