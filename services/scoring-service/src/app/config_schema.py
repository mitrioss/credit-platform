from common.config.base_config import BaseConfig
from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    """Конфиг приложения."""
    host: str = Field(..., alias='host')
    port: int = Field(..., alias='port')
    debug: bool = Field(..., alias='debug')
    title: str = Field(..., alias='title')
    version: str = Field(..., alias='version')


class ServiceConfig(BaseModel):
    url: str = Field(..., alias='url')
    timeout: int = Field(..., alias='timeout')
    retries: int = Field(..., alias='retries')
    retry_delay: int = Field(..., alias='retry_delay')


class APIConfig(BaseModel):
    data_service: ServiceConfig
    antifraud_service: ServiceConfig


class KafkaConfig(BaseModel):
    """Конфиг Kafka."""
    host: str = Field(..., alias='host')
    port: int = Field(..., alias='port')
    timeout_ms: int = Field(..., alias='timeout_ms')
    topic: str = Field(..., alias='topic')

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
    api: APIConfig
    kafka: KafkaConfig
    monitoring: MonitoringConfig
