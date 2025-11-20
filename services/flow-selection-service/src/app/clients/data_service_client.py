import logging
from typing import Any

from common.clients.base_client import Client
from common.exceptions.exception import (
    ClientConnectionError,
    ClientHttpError,
    DataServiceUnavailableError,
)
from common.types.enums import FlowType

logger = logging.getLogger(__name__)

class DataServiceClient(Client):
    """Реализация клиента для взаимодействия с сервисом данных."""

    async def get_products(
            self,
            flow_type: FlowType
    ) -> Any:
        """Запрашивает кредитные продукты используя flow_type.

        Returns:
            Список продуктов или None.

        Raises:
            DataServiceUnavailableError: если сервис данных недоступен
              или вернул ошибку.
        """
        try:
            return await self.get(f'/api/v1/products?flow_type={flow_type.value}')

        except ClientHttpError as e:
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

    async def get_user_data(self, phone: str) -> Any:
        """Запрашивает данные пользователя по номеру телефона.

        Returns:
            Произвольный объект с данными пользователя или None,
            если пользователь не найден.

        Raises:
            DataServiceUnavailableError: если сервис данных недоступен
              или вернул ошибку.
        """
        try:
            return await self.get(f'/api/v1/user-data?phone={phone}')

        except ClientHttpError as e:
            if e.status_code == 404:
                return None
            logger.error(f'Ошибка HTTP {e.status_code}'
                        f'при обращении к data-service: {e.message}')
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
