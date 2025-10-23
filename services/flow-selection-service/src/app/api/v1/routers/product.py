
"""Маршруты API для работы с продуктами клиентов в сервисе подбора потоков."""

from common.exceptions.exception import DataServiceUnavailableError
from common.schemas.user import PhoneRequest
from fastapi import APIRouter, Depends, HTTPException

from app.api.v1.routers.depends import get_product_service
from app.api.v1.schemas.schema import FlowResponse
from app.services.product_service import ProductService

product_router = APIRouter(tags=['Продукты для клиентов'], prefix='/api/v1')

@product_router.post(
    '/products/',
    summary='Получение продукта по номеру телефона',
    response_model=FlowResponse,
)
async def get_products(
    request: PhoneRequest,
    service: ProductService = Depends(get_product_service)
    ) -> FlowResponse:
    """Возвращает продукты клиента, соответствующие указанному номеру телефона.

    Raises:
        HTTPException: 502 — если источник данных недоступен;
            500 — при любой другой непредвиденной ошибке.
    """
    try:
        return await service.get_products(request.phone)
    except DataServiceUnavailableError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
