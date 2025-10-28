from common.config.base_conifg import BaseConfig
from pydantic import BaseModel, Field
from sqlalchemy.engine import URL


class AppConfig(BaseModel):
    host: str = Field(..., alias='host')
    port: int = Field(..., alias='port')
    debug: bool = Field(..., alias='debug')
    title: str = Field(..., alias='title')
    version: str = Field(..., alias='version')


class StorageConfig(BaseModel):
    type: str = Field(..., alias='type')
    user: str = Field(..., alias='user')
    password: str = Field(..., alias='password')
    host: str = Field(..., alias='host')
    port: int = Field(..., alias='port')
    name: str = Field(..., alias='name')

    @property
    def url(self) -> URL:
        """Возвращает SQLAlchemy URL, собранный из параметров."""
        return URL.create(
                'postgresql+asyncpg',
                username=self.user,
                password=self.password,
                host=self.host,
                port=self.port,
                database=self.name,
        )
    @property
    def url_for_alembic(self) -> str:
        """Возвращает url (формата строки) до базы данных, собранный из параметров."""
        return (
            f'postgresql+asyncpg://{self.user}:{self.password}@'
            f'{self.host}:{self.port}/{self.name}'
        )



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
    storage: StorageConfig
    kafka: KafkaConfig
