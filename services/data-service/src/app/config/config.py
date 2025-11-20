import os

from common.config.base_conifg import BaseConfig
from pydantic import BaseModel, Field
from sqlalchemy import make_url
from sqlalchemy.engine import URL


class AppConfig(BaseModel):
    host: str = Field(..., alias='host')
    port: int = Field(..., alias='port')
    debug: bool = Field(..., alias='debug')
    title: str = Field(..., alias='title')
    version: str = Field(..., alias='version')


class StorageConfig(BaseModel):
    type: str = Field(..., alias='type')

    @property
    def url(self) -> URL:
        """Создаёт SQLAlchemy URL из DATABASE_URL из окружения."""
        db_url = os.getenv('DATABASE_URL')
        if not db_url:
            raise RuntimeError('DATABASE_URL не установлена в окружении.')
        return make_url(db_url)


class KafkaConfig(BaseModel):
    """Конфиг Kafka."""
    host: str = Field(..., alias='host')
    port: int = Field(..., alias='port')
    session_timeout_ms: int = Field(..., alias='session_timeout_ms')
    retry_timeout_ms: int = Field(..., alias='retry_timeout_ms')
    topic: str = Field(..., alias='topic')
    group_id: str = Field(..., alias='group_id')

    @property
    def url(self) -> str:
        """Возвращает полный URL брокера Kafka."""
        return f'{self.host}:{self.port}'


class LoggingConfig(BaseModel):
    level: str = Field(..., alias='level')
    format: str = Field(..., alias='format')


class PrometheusConfig(BaseModel):
    enabled: bool = Field(..., alias='enabled')
    scrape_interval: int = Field(..., alias='scrape_interval')


class JaegerConfig(BaseModel):
    enabled: bool = Field(..., alias='enabled')
    endpoint: str = Field(..., alias='endpoint')


class MonitoringConfig(BaseModel):
    prometheus: PrometheusConfig
    jaeger: JaegerConfig
    logging: LoggingConfig

class Config(BaseConfig):
    app: AppConfig
    storage: StorageConfig
    kafka: KafkaConfig
    monitoring: MonitoringConfig
