from typing import Annotated

from common.schemas.product import Product
from common.types.enums import FlowType
from fastapi import APIRouter, Depends, HTTPException
from fastapi.params import Query
from pydantic import ValidationError

from app.api.depends import get_product_service
from app.services.product_service import ProductService

product_router = APIRouter(tags=['Кредитные продукты'], prefix='/api/v1')

@product_router.get(
    '/products',
    response_model=list[Product],
    summary='Получение списка продуктов с возможностью фильтрации по типу флоу.',
)
async def get_products(
        flow_type: Annotated[
        FlowType | None,
        Query(description='Тип флоу: pioneer / repeater')
    ] = None,
    service: ProductService = Depends(get_product_service)
) -> list[Product]:
    """Получает список продуктов с учётом опционального фильтра по типу флоу.

    Args:
        flow_type: Тип флоу (`pioneer` или `repeater`), используемый для фильтрации.
        service: Сервис, предоставляющий доступ к продуктам.

    Raises:
        HTTPException:
            422 - неверные параметры запроса,
            500 - внутренняя ошибка сервера.

    Returns:
        list[Product]: Список доступных продуктов.
    """

    try:
        return await service.get_products(flow_type)

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
