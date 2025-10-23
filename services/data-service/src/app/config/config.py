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

class Config(BaseConfig):
    app: AppConfig
