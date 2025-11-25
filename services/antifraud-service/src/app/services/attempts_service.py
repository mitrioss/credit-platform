import logging
import time

from common.exceptions.exception import CacheUnavailableError

from app.data_sources.protocols.cache import CacheProtocol

logger = logging.getLogger(__name__)


class AttemptsService:
    """Сервис, где каждая попытка — отдельный ключ с TTL."""

    def __init__(self, cache: CacheProtocol):
        self.cache = cache

    async def increment_attempt(self, phone: str) -> None:
        """Создаёт отдельный ключ под попытку."""

        timestamp = int(time.time() * 1000)
        key = f'attempts:{phone}:{timestamp}'

        try:
            await self.cache.set(key, '1')

        except CacheUnavailableError:
            logger.error('Redis unavailable while setting attempt', exc_info=True)
            raise

    async def get_attempts_count(self, phone: str) -> int:
        """Количество попыток за последние n часов: просто считаем ключи."""

        try:
            keys = await self.cache.scan_keys(f'attempts:{phone}:*')
            return len(keys)

        except CacheUnavailableError:
            logger.error('Redis unavailable in get_attempts_count', exc_info=True)
            raise
