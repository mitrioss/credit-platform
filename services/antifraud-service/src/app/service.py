import argparse
import logging
import os
import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import partial
from pathlib import Path
from typing import TypedDict

import httpx
import uvicorn
from fastapi import FastAPI

from app.api.routers.health import health_router
from app.api.v1.routers.antifraud import antifraud_router
from app.config.rules_config import RulesConfig
from app.config_schema import Config
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.external.clients.data_service_client import DataServiceClient
from app.external.redis.client import RedisClient
from app.services.antifraud_service import AntifraudService
from app.services.attempts_service import AttemptsService
from app.services.checkers.pioneer import PioneerChecker
from app.services.checkers.repeater import RepeaterChecker

logger = logging.getLogger(__name__)
rules_config = RulesConfig.load(Path(__file__).parent / 'config' / 'rules')


class State(TypedDict):
    antifraud_service: AntifraudService
    attempts_service: AttemptsService


async def setup_data_service_client(
    config: Config,
    session: httpx.AsyncClient,
) -> DataServiceClient:
    """Инициализирует клиент для data-service."""
    logger.info('Initializing data-service client...')
    return DataServiceClient(
        base_url=config.api.data_service_url,
        timeout=config.api.timeout,
        retries=config.api.retries,
        retry_delay=config.api.retry_delay,
        session=session
    )


async def setup_redis(config: Config) -> RedisClient:
    """Инициализирует Redis клиент и подключается."""
    logger.info('Connecting to Redis...')
    redis = RedisClient(
        host=config.redis.host,
        port=config.redis.port,
        ttl=config.redis.ttl,
        prefix=config.redis.prefix,
    )
    await redis.connect()
    logger.info('Redis connection established')
    return redis


async def setup_antifraud_service(
    attempts_service: AttemptsService,
    data_service_client: DataServiceClient,
    pioneer_checker: PioneerChecker,
    repeater_checker: RepeaterChecker,
) -> AntifraudService:
    """Инициализирует AntifraudService."""

    logger.info('Setting up antifraud service...')

    data_service_repository = DataServiceRepository(
        data_service_client=data_service_client
    )

    logger.info('Antifraud service initialized')

    return AntifraudService(
        attempts_service,
        data_service_repository,
        pioneer_checker,
        repeater_checker,
    )


@asynccontextmanager
async def lifespan(
    app: FastAPI,  # noqa: ARG001
    config: Config
) -> AsyncGenerator[dict[str, object], None]:

    service_name = config.app.title
    logger.info(f'Starting service: {service_name}')

    async with httpx.AsyncClient(timeout=httpx.Timeout(config.api.timeout)) as session:
        data_service_client = await setup_data_service_client(config, session)
        redis = await setup_redis(config)

        attempts_service = AttemptsService(cache=redis)
        pioneer_checker = PioneerChecker(
            pioneer_rules=rules_config.pioneer,
            attempts_service=attempts_service,
        )
        repeater_checker = RepeaterChecker(
            repeater_rules=rules_config.repeater,
        )

        antifraud_service = await setup_antifraud_service(
            attempts_service=attempts_service,
            data_service_client=data_service_client,
            pioneer_checker=pioneer_checker,
            repeater_checker=repeater_checker,
        )

        logger.info('Service startup completed')

        yield {
            'antifraud_service': antifraud_service,
            'attempts_service': attempts_service,
        }

        await redis.disconnect()
        logger.info(f'Stopping service: {service_name}')


def create_app(config: Config) -> FastAPI:
    partial_lifespan = partial(lifespan, config=config)

    app = FastAPI(
        title=config.app.title,
        version=config.app.version,
        debug=config.app.debug,
        lifespan=partial_lifespan,
    )

    app.include_router(antifraud_router)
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

    logger.info('Configuration file loaded: %s', Path(config_file).resolve())
    logger.info('Active configuration: %s', config.model_dump())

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
