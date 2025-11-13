import os
from typing import Any

from sqlalchemy.orm import DeclarativeBase

USERNAME: str = os.getenv('USERNAME', '').strip()

class Base(DeclarativeBase):
    """Базовый класс для всех моделей с префиксом username."""
    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if not hasattr(cls, '__tablename__'):
            cls.__tablename__ = f'{USERNAME}_{cls.__name__.lower()}'
        elif USERNAME and not cls.__tablename__.startswith(USERNAME):
            cls.__tablename__ = f'{USERNAME}_{cls.__tablename__}'
