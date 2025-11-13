from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Базовый класс для всех моделей с префиксом username."""
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if not hasattr(cls, "__tablename__"):
            cls.__tablename__ = f"{USERNAME}_{cls.__name__.lower()}"
        elif USERNAME and not cls.__tablename__.startswith(USERNAME):
            cls.__tablename__ = f"{USERNAME}_{cls.__tablename__}"
