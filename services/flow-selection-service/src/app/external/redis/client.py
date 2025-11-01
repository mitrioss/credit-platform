import json
from collections.abc import Awaitable
from typing import Any, cast

from common.system.middleware import logger
from redis.asyncio import Redis


class RedisClient:
    """Реализация редиса для кэширования"""
    def __init__(self, host: str, port: int, ttl: int):
        self._host = host
        self._port = port
        self._ttl = ttl
        self._client: Redis | None = None

    async def connect(self) -> None:
        """Создаёт подключение к Redis."""
        try:
            self._client = Redis(
                host=self._host,
                port=self._port,
                decode_responses=True,
            )
            await cast(Awaitable[bool], self._client.ping())
            logger.info(f'Подключение к Redis установлено: {self._host}:{self._port}')
        except Exception as e:
            logger.warning(f'Не удалось подключиться к Redis: {e}')
            self._client = None

    async def disconnect(self) -> None:
        """Закрывает соединение с Redis."""
        if self._client:
            await self._client.aclose()
            logger.info('Соединение с Redis закрыто.')

    async def get(self, key: str) -> Any | None:
        if not self._client:
            return None
        try:
            value = await self._client.get(key)
            if value is None:
                return None
            return json.loads(value)
        except Exception as e:
            logger.warning(f'Redis недоступен при GET-{key}: {e}')
            return None

    async def set(self, key: str, value: Any) -> None:
        if not self._client:
            return
        try:
            await self._client.set(
                key,
                json.dumps(value, ensure_ascii=False),
                ex=self._ttl
            )

        except Exception as e:
            logger.warning(f'Redis недоступен при SET-{key}: {e}')

    async def delete(self, key: str) -> None:
        """Удалить значение по ключу."""
        if not self._client:
            return
        try:
            await self._client.delete(key)
        except Exception as e:
                logger.warning(f'Redis недоступен при DELETE-{key}: {e}')
