from typing import Protocol

from common.types.enums import FlowType

from app.data_sources.models.product import Product as ProductORM


class ProductRepositoryProtocol(Protocol):
    """Описывает операции для получения списка продуктов по типу флоу."""

    async def get_products(
        self,
        flow_type: FlowType | None = None
    ) -> list[ProductORM]: ...
