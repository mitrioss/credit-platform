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
from common.core.logging import setup_logging
from common.core.metrics import init_service_metrics, shutdown_service_metrics
from common.core.tracing import (
    instrument_fastapi,
    instrument_httpx,
    instrument_kafka,
    setup_tracing,
)
from common.middleware.metrics import metrics_middleware
from fastapi import FastAPI

from app.api.routers.health import health_router
from app.api.routers.metrics import metric_router
from app.api.v1.routers.scoring import scoring_router
from app.config.rules_config import RulesConfig
from app.config_schema import Config, KafkaConfig
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.external.clients.antifraud_service_client import AntifraudServiceClient
from app.external.clients.data_service_client import DataServiceClient
from app.external.kafka.producer import KafkaProducer
from app.services.antifraud_service import AntifraudService
from app.services.scorer.history import HistoryScorer
from app.services.scorer.pioneer import PioneerScorer
from app.services.scorer.repeater import RepeaterScorer
from app.services.scoring_service import ScoringService

logger = logging.getLogger(__name__)
rules_config = RulesConfig.load(Path(__file__).parent / 'config' / 'rules')


class State(TypedDict):
    scoring_service: ScoringService

def setup_observability(config: Config) -> None:
    """Инициализация трейсинга и метрик."""

    service_name = config.app.title
    service_version = config.app.version

    setup_tracing(service_name, config.monitoring.jaeger.enabled)
    init_service_metrics(service_name, service_version)

async def setup_data_service_client(
    config: Config, session: httpx.AsyncClient
) -> DataServiceClient:
    logger.info('Initializing data-service client...')
    data_cfg = config.api.data_service

    return DataServiceClient(
        base_url=data_cfg.url,
        timeout=data_cfg.timeout,
        retries=data_cfg.retries,
        retry_delay=data_cfg.retry_delay,
        session=session,
    )

async def setup_antifraud_service_client(
    config: Config, session: httpx.AsyncClient
) -> AntifraudServiceClient:
    logger.info('Initializing antifraud-service client...')
    af_cfg = config.api.antifraud_service

    return AntifraudServiceClient(
        base_url=af_cfg.url,
        timeout=af_cfg.timeout,
        retries=af_cfg.retries,
        retry_delay=af_cfg.retry_delay,
        session=session,
    )

async def setup_producer(config: Config) -> KafkaProducer:
    """Инициализирует и запускает Kafka producer."""

    logger.info('Connecting to Kafka...')

    kafka_cfg = KafkaConfig(
        host=config.kafka.host,
        port=config.kafka.port,
        timeout_ms=config.kafka.timeout_ms,
        topic=config.kafka.topic,
    )

    producer = KafkaProducer(kafka_cfg)
    await producer.start()
    return producer

async def setup_scoring_service(
    data_service_client: DataServiceClient,
    antifraud_service_client: AntifraudServiceClient,
    producer: KafkaProducer,
) -> ScoringService:
    logger.info('Setting up scoring-service...')

    repository = DataServiceRepository(data_service_client)
    antifraud_service = AntifraudService(antifraud_service_client)

    history_scorer = HistoryScorer(rules_config.repeater)
    pioneer_scorer = PioneerScorer(rules_config.pioneer)
    repeater_scorer = RepeaterScorer(
        repeater_rules=rules_config.repeater,
        history_scorer=history_scorer,
    )

    logger.info('Antifraud service initialized')

    return ScoringService(
        repository,
        pioneer_scorer,
        repeater_scorer,
        antifraud_service,
        producer,
    )

@asynccontextmanager
async def lifespan(
    app: FastAPI,  # noqa: ARG001
    config: Config
) -> AsyncGenerator[dict[str, object], None]:
    logger.info(f'Запуск сервиса {config.app.title}')

    setup_observability(config)

    async with httpx.AsyncClient() as session:
        data_service_client = await setup_data_service_client(config, session)
        antifraud_service_client = await setup_antifraud_service_client(config, session)
        kafka_producer = await setup_producer(config)

        scoring_service = await setup_scoring_service(
            data_service_client,
            antifraud_service_client,
            kafka_producer,
        )

        yield {'scoring_service': scoring_service}

        await kafka_producer.stop()
        shutdown_service_metrics()
        logger.info(f'Остановка сервиса {config.app.title}')


def create_app(config: Config) -> FastAPI:
    setup_logging(config.monitoring.logging)

    app = FastAPI(
        title=config.app.title,
        version=config.app.version,
        debug=config.app.debug,
        lifespan=partial(lifespan, config=config),
    )

    if config.monitoring.jaeger.enabled:

        instrument_fastapi(app)
        instrument_httpx()
        instrument_kafka()

    @app.middleware('http')
    async def add_metrics(request, call_next):  # type: ignore[no-untyped-def]
        return await metrics_middleware(request, call_next, config.app.title)

    app.include_router(scoring_router)
    app.include_router(health_router)
    app.include_router(metric_router)

    return app

def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    )

    parser = argparse.ArgumentParser()
    parser.add_argument('-c', '--config', required=False, type=str)

    options, _ = parser.parse_known_args(sys.argv[1:])
    config_file = options.config or os.getenv('CONFIG_FILE')

    if not config_file:
        raise RuntimeError('CONFIG_FILE env var or --config must be provided')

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
