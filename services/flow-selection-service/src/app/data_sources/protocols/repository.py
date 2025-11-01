from typing import Protocol

from common.schemas.product import Product
from common.schemas.user import User
from common.types.enums import FlowType


class RepositoryProtocol(Protocol):
    """Протокол для взаимодействия с БД."""
    async def get_products(self, flow_type: FlowType) -> list[Product]: ...

    async def get_user_by_phone(self, phone: str) -> User | None: ...
