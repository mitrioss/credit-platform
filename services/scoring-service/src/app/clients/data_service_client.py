"""HTTP-клиент scoring-сервиса для взаимодействия с data-service."""

from typing import Any

from common.clients.base_client import Client, RequestData
from common.exceptions.exception import (
    ClientConnectionError,
    ClientHttpError,
    DataServiceUnavailableError,
    UserNotFoundError,
)
from common.system.middleware import logger


class DataServiceClient(Client):
    async def get_user_data(self, phone: str) -> Any:
        """Возвращает данные пользователя по номеру телефона."""
        try:
            return await self.get(f'/api/v1/user-data?phone={phone}')

        except ClientHttpError as e:
            if e.status_code == 404:
                raise UserNotFoundError(f'Пользователь {phone} не найден') from e
            logger.error(
                f'Ошибка HTTP {e.status_code}'
                f' при обращении к data-service: {e.message}'
            )
            raise DataServiceUnavailableError(
                f'Ошибка HTTP {e.status_code} при обращении к data-service'
            ) from e

        except ClientConnectionError as e:
            logger.error('Проблемы с подключением к data-service', exc_info=True)
            raise DataServiceUnavailableError('Data-service недоступен') from e

        except Exception as e:
            logger.error(
                'Неожиданная ошибка при обращении к data-service',
                exc_info=True
            )
            raise DataServiceUnavailableError(
                'Неожиданная ошибка в data-service'
            ) from e

    async def put_user_data(self, data: RequestData) -> Any:
        """Отправляет PUT-запрос в data-service и обрабатывает ошибки."""
        try:
            return await self.put('/api/v1/user-data', data)

        except ClientHttpError as e:
            if e.status_code == 409:
                raise ValueError(
                    f'Конфликт данных при обновлении пользователя: {e.message}'
                ) from e

            if e.status_code == 404:
                raise UserNotFoundError('Пользователь не найден для обновления') from e

            logger.error(
                f'Ошибка HTTP {e.status_code}'
                f' при обращении к data-service: {e.message}')
            raise DataServiceUnavailableError(
                f'Ошибка HTTP {e.status_code} при обращении к data-service'
            ) from e

        except ClientConnectionError as e:
            logger.error('Проблемы с подключением к data-service', exc_info=True)
            raise DataServiceUnavailableError('Data-service недоступен') from e

        except Exception as e:
            logger.error(
                'Неожиданная ошибка при обращении к data-service',
                exc_info=True
            )
            raise DataServiceUnavailableError(
                'Неожиданная ошибка в data-service'
            ) from e
