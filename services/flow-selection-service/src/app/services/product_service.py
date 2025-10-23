"""Бизнес-логика подбора продуктов на основе данных клиента."""

from common.types.enums import FlowType

from app.api.v1.schemas.schema import FlowResponse
from app.data_sources.protocols.repository import RepositoryProtocol


class ProductService:
    """Сервис, определяющий подходящие продукты."""

    def __init__(self, repository: RepositoryProtocol):
        """Инициализирует сервис с репизиторием."""
        self.repository = repository

    async def get_products(self, phone: str) -> FlowResponse:
        """Возвращает продукты и тип клиента в зависимости от того, найден ли клиент.

        Новый клиент (не найден по номеру телефона) получает продукты `pioneer`,
        повторный — продукты `repeater`.
        """
        if await self.repository.get_user_by_phone(phone) is None:
            flow_type = FlowType.pioneer
            products = self.repository.get_pioneer_products()
        else:
            flow_type = FlowType.repeater
            products = self.repository.get_repeater_products()

        return FlowResponse(flow_type=flow_type, available_products=products)
