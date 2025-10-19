from fastapi import APIRouter

from app.api.v1.schemas.client import FlowResponse, PhoneRequest
from app.data_sources.product import product_repository
from app.services.product import get_flow_for_phone

product_router = APIRouter(tags=['Продукты для клиентов'], prefix='/api/v1')


@product_router.post(
    '/products/',
    summary='Получение продукта по номеру телефона',
    response_model=FlowResponse,
)
def get_products(request: PhoneRequest) -> FlowResponse:
    phone = request.phone
    flow_type, products = get_flow_for_phone(phone)

    if flow_type == 'pioneer':
        product_repository.add_client(phone)

    return FlowResponse(flow_type=flow_type, available_products=products)
