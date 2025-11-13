import os
from typing import Any

from sqlalchemy.orm import DeclarativeBase

USERNAME: str = os.getenv('USERNAME', '').strip()

class Base(DeclarativeBase):
    """Базовый класс для всех моделей с префиксом username."""
    def __init_subclass__(cls, **kwargs: Any):
        tablename = getattr(cls, '__tablename__', None)
        if USERNAME:
            if not tablename:
                cls.__tablename__ = f'{USERNAME}_{cls.__name__.lower()}'
            elif not tablename.startswith(USERNAME + '_'):
                cls.__tablename__ = f'{USERNAME}_{tablename}'
