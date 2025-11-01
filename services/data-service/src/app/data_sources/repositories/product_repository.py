from common.schemas.product import Product as ProductSchema
from common.types.enums import FlowType
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.data_sources.models.product import Product as ProductORM


class ProductRepository:
    """Репозиторий для доступа к продуктам в PostgreSQL."""

    def __init__(self, session_maker: async_sessionmaker[AsyncSession]) -> None:
        self._session_maker = session_maker

    async def get_products(
            self,
            flow_type: FlowType | None = None
    ) -> list[ProductSchema]:
        """Возвращает список продуктов, при необходимости фильтруя по типу флоу."""
        async with self._session_maker() as session:
            sql_request = select(ProductORM)
            if flow_type:
                sql_request = sql_request.where(ProductORM.flow_type == flow_type)

            result = await session.scalars(sql_request)
            products = result.all()

            return [
                ProductSchema.model_validate(product, from_attributes=True)
                for product in products
            ]
