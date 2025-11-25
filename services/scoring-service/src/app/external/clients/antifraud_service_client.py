import logging
from typing import Any

from common.clients.base_client import Client, RequestData
from common.exceptions.exception import (
    AntifraudServiceUnavailableError,
    ClientConnectionError,
    ClientHttpError,
)

from app.api.v1.schemas.antifraud_response import AntifraudResponse

logger = logging.getLogger(__name__)

class AntifraudServiceClient(Client):
    """Реализация клиента для взаимодействия с сервисом данных."""

    async def _post(self, url: str, data: RequestData | None = None) -> dict[str, Any]:
        """Отправляет POST-запрос в antifraud-service и обрабатывает ошибки."""

        try:
            return await self.post(url, data)

        except ClientHttpError as e:
            logger.error(
                f'Antifraud-service HTTP error {e.status_code} '
                f'while calling {url}: {e!s}'
            )
            raise AntifraudServiceUnavailableError(
                f'HTTP {e.status_code} when calling antifraud-service'
            ) from e

        except ClientConnectionError as e:
            logger.error('Failed to connect to antifraud-service', exc_info=True)
            raise AntifraudServiceUnavailableError(
                'Antifraud-service is unavailable'
            ) from e

        except Exception as e:
            logger.error('Unexpected error in antifraud-service client', exc_info=True)
            raise AntifraudServiceUnavailableError('Unexpected error') from e

    async def pioneer_check(self, data: RequestData) -> AntifraudResponse:
        """Проверка pioneer через antifraud-service."""

        raw = await self._post('/api/v1/antifraud/pioneer/check', data)
        return AntifraudResponse(**raw)

    async def repeater_check(self, data: RequestData) -> AntifraudResponse:
        """Проверка repeater через antifraud-service."""

        raw = await self._post('/api/v1/antifraud/repeater/check', data)
        return AntifraudResponse(**raw)
