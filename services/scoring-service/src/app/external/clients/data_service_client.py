import logging
from typing import Any

from common.clients.base_client import Client
from common.exceptions.exception import (
    ClientConnectionError,
    ClientHttpError,
    DataServiceUnavailableError,
    UserNotFoundError,
)

logger = logging.getLogger(__name__)


class DataServiceClient(Client):
    """Реализация клиента для взаимодействия с сервисом данных."""

    async def get_user_data(self, phone: str) -> Any:
        """Запрашивает данные пользователя по номеру телефона."""

        try:
            return await self.get(f'/api/v1/user-data?phone={phone}')

        except ClientHttpError as e:
            if e.status_code == 404:
                raise UserNotFoundError(f'User with phone {phone} not found') from e

            logger.error(
                f'Data-service HTTP error {e.status_code} '
                f'while fetching user data: {e!s}'
            )
            raise DataServiceUnavailableError(
                f'HTTP {e.status_code} error while calling data-service'
            ) from e

        except ClientConnectionError as e:
            logger.error('Failed to connect to data-service', exc_info=True)
            raise DataServiceUnavailableError('Data-service is unavailable') from e

        except Exception as e:
            logger.error('Unexpected error in data-service client', exc_info=True)
            raise DataServiceUnavailableError(
                'Unexpected error in data-service'
            ) from e
