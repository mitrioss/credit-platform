from common.config.base_conifg import BaseConfig
from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    host: str = Field(..., alias='host')
    port: int = Field(..., alias='port')
    debug: bool = Field(..., alias='debug')
    title: str = Field(..., alias='title')
    version: str = Field(..., alias='version')


class StorageConfig(BaseModel):
    type: str = Field(..., alias='type')
    url: str | None = Field(default=None, alias='url')  # Скоро бд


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


class Config(BaseConfig):
    app: AppConfig
    kafka: KafkaConfig
