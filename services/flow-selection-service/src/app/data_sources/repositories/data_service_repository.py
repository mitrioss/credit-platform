from collections.abc import Iterable

from common.schemas.product import Product
from common.schemas.user import User

from app.clients.data_service_client import DataServiceClient


class DataServiceRepository:
    """Репозиторий, предоставляющий доступ к данным из data-service.

    Args:
        client (DataClient): клиент для обращения к data-service.
        pioneer_products (Iterable[Product] | None): необязательный список продуктов
            для клиентов типа pioneer. Если не указан, будет пустой список.
        repeater_products (Iterable[Product] | None): необязательный список продуктов
            для клиентов типа repeater. Если не указан, будет пустой список.
    """
    def __init__(
            self,
            data_service_client: DataServiceClient,
            pioneer_products: Iterable[Product] | None = None,
            repeater_products: Iterable[Product] | None = None,
    ) -> None:
        self.client = data_service_client
        self.pioneer_products = list(pioneer_products) if pioneer_products else []
        self.repeater_products = list(repeater_products) if repeater_products else []

    def get_pioneer_products(self) -> list[Product]:
        """Вернуть список продуктов для новых клиентов (pioneer)."""
        return self.pioneer_products

    def get_repeater_products(self) -> list[Product]:
        """Вернуть список продуктов для повторных клиентов (repeater)."""
        return self.repeater_products

    async def get_user_by_phone(self, phone: str) -> User | None:
        """Получить данные пользователя по номеру телефона из data-service.

        Возвращает User или бросает UserNotFoundError.
        """
        data = await self.client.get_user_data(phone)
        if data:
            profile_data = data.get('profile', {})
            return User(phone=phone, **profile_data)
        return None
