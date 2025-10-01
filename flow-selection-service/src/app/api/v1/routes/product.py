from fastapi import APIRouter

from app.api.v1.schemas.client import FlowResponse, PhoneRequest
from app.services.product import get_flow_for_phone

product_router = APIRouter(
    tags=['Продукты для клиентов'],
    prefix='/api/v1'
)

@product_router.post(
    '/products/',
    summary='Получение продукта по номеру телефона',
    response_model=FlowResponse
)
def get_products(request: PhoneRequest) -> FlowResponse:
    return get_flow_for_phone(request.phone)
