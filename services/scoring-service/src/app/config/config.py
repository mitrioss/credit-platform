from common.config.base_conifg import BaseConfig
from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    """Конфиг приложения."""
    host: str = Field(..., alias='host')
    port: int = Field(..., alias='port')
    debug: bool = Field(..., alias='debug')
    title: str = Field(..., alias='title')
    version: str = Field(..., alias='version')


class APIConfig(BaseModel):
    """Конфиг Клиента."""
    data_service_url: str = Field(..., alias='data_service_url')
    timeout: int = Field(..., alias='timeout')
    retries: int = Field(..., alias='retries')
    retry_delay: int = Field(..., alias='retry_delay')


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

class Config(BaseConfig):
    app: AppConfig
    api: APIConfig
    kafka: KafkaConfig
