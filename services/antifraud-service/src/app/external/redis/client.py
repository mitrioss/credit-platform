import logging
from collections.abc import Awaitable
from typing import Any, cast

from common.exceptions.exception import CacheUnavailableError

from redis.asyncio import Redis

logger = logging.getLogger(__name__)


class RedisClient:
    """Redis-клиент для хранения заявок (каждая заявка — отдельный ключ)."""

    def __init__(self, host: str, port: int, ttl: int, prefix: str = ''):
        self._host = host
        self._port = port
        self._ttl = ttl
        self._prefix = prefix
        self._client: Redis | None = None

    def _full_key(self, key: str) -> str:
        return f'{self._prefix}:{key}' if self._prefix else key

    async def is_connected(self) -> bool:
        if not self._client:
            return False
        try:
            await cast(Awaitable[bool], self._client.ping())
            return True

        except Exception:
            return False

    async def connect(self) -> None:
        try:
            self._client = Redis(
                host=self._host,
                port=self._port,
                decode_responses=True,
            )
            await cast(Awaitable[bool], self._client.ping())
        except Exception as e:
            raise CacheUnavailableError('Redis unavailable') from e

    async def disconnect(self) -> None:
        if self._client:
            await self._client.aclose()

    async def set(self, key: str, value: Any) -> None:
        """Создаёт ключ с TTL."""
        if not self._client:
            raise CacheUnavailableError('Redis not connected')

        try:
            full = self._full_key(key)
            await self._client.set(full, value, ex=self._ttl)
        except Exception as e:
            raise CacheUnavailableError('Redis write error') from e

    async def scan_keys(self, pattern: str) -> list[str]:
        """Возвращает список всех ключей по шаблону."""

        if not self._client:
            raise CacheUnavailableError('Redis not connected')

        try:
            cursor = 0
            results: list[str] = []
            pattern = self._full_key(pattern)

            while True:
                cursor, keys = await self._client.scan(cursor=cursor, match=pattern)
                results.extend(keys)
                if cursor == 0:
                    break

            return results
        except Exception as e:
            raise CacheUnavailableError('Redis read error') from e
