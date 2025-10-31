from typing import Protocol

from common.schemas.product import Product
from common.types.enums import FlowType


class ProductRepositoryProtocol(Protocol):
    async def get_products(self,
            flow_type: FlowType | None = None
    ) -> list[Product]: ...
