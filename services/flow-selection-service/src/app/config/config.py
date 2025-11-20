from common.config.base_conifg import BaseConfig
from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    host: str = Field(..., alias='host')
    port: int = Field(..., alias='port')
    debug: bool = Field(..., alias='debug')
    title: str = Field(..., alias='title')
    version: str = Field(..., alias='version')


class APIConfig(BaseModel):
    data_service_url: str = Field(..., alias='data_service_url')
    timeout: int = Field(..., alias='timeout')
    retries: int = Field(..., alias='retries')
    retry_delay: int = Field(..., alias='retry_delay')

class RedisConfig(BaseModel):
    host: str = Field(..., alias='host')
    port: int = Field(..., alias='port')
    ttl: int = Field(300, description='ttl')
    prefix: str = Field(..., alias='prefix')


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
    redis: RedisConfig
    monitoring: MonitoringConfig
