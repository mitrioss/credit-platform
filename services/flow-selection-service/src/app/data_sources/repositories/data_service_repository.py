
from common.schemas.product import Product
from common.schemas.user import User
from common.types.enums import FlowType

from app.clients.data_service_client import DataServiceClient


class DataServiceRepository:
    """Репозиторий, предоставляющий доступ к данным из data-service.

    Args:
        data_service_client (DataServiceClient): клиент для обращения к data-service.
    """
    def __init__(
            self,
            data_service_client: DataServiceClient,
    ) -> None:
        self.client = data_service_client
    async def get_products(self, flow_type: FlowType) -> list[Product]:
        products = await self.client.get_products(flow_type)
        return [Product(**product) for product in products]

    async def get_user_by_phone(self, phone: str) -> User | None:
        """Получить данные пользователя по номеру телефона из data-service.

        Возвращает User или бросает UserNotFoundError.
        """
        data = await self.client.get_user_data(phone)
        if data:
            profile_data = data.get('profile', {})
            return User(phone=phone, **profile_data)
        return None
