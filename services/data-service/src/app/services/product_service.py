from common.schemas.product import Product
from common.types.enums import FlowType

from app.data_sources.protocols.product_repository import (
    ProductRepositoryProtocol,
)


class ProductService:
    """Сервис для работы с кредитными продуктами."""

    def __init__(self, product_repository: ProductRepositoryProtocol):
        self.product_repository = product_repository

    async def get_products(self, flow_type: FlowType | None = None) -> list[Product]:
        """Возвращает список продуктов, фильтруя по типу флоу при необходимости."""

        products_orm = await self.product_repository.get_products(flow_type)

        return [
            Product.model_validate(p, from_attributes=True)
            for p in products_orm
        ]
