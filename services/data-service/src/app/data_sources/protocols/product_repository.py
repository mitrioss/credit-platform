from typing import Protocol

from common.schemas.product import Product
from common.types.enums import FlowType


class ProductRepositoryProtocol(Protocol):
    """Описывает операции для получения списка продуктов по типу флоу."""
    async def get_products(
        self,
        flow_type: FlowType | None = None
    ) -> list[Product]: ...
