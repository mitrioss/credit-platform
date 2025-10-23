
"""Схемы ответов API версии v1 для работы с продуктами."""

from common.schemas.product import Product
from common.types.enums import FlowType
from pydantic import BaseModel


class FlowResponse(BaseModel):
    """Схема с типом клиента и списоком доступных продуктов.

    Атрибуты:
        flow_type: Тип клиента.
        available_products: Список продуктов, доступные клиенту.
    """
    flow_type: FlowType
    available_products: list[Product]
