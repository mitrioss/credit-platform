
from common.schemas.user import PhoneRequest
from fastapi import APIRouter, Depends, HTTPException

from app.api.v1.schemas.schema import FlowResponse
from app.data_sources.repositories.product_repository import (
    PIONEER_DEFAULT_PRODUCTS,
    REPEATER_DEFAULT_PRODUCTS,
    ProductRepository,
)
from app.services.product_service import ProductService

product_router = APIRouter(tags=['Продукты для клиентов'], prefix='/api/v1')

product_repository = ProductRepository(
    pioneer_products=PIONEER_DEFAULT_PRODUCTS,
    repeater_products=REPEATER_DEFAULT_PRODUCTS,
)

def get_product_repository() -> ProductRepository:
    return product_repository

def get_product_service(
    product_repository: ProductRepository = Depends(get_product_repository)
) -> ProductService:
    return ProductService(product_repository)


@product_router.post(
    '/products/',
    summary='Получение продукта по номеру телефона',
    response_model=FlowResponse,
)
def get_products(
    request: PhoneRequest,
    service: ProductService = Depends(get_product_service)
    ) -> FlowResponse:
    try:
        return service.get_products(request.phone)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
