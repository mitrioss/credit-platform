from app.api.v1.schemas.client import FlowResponse
from app.data_sources.product import product_repository


def get_flow_for_phone(phone: str) -> FlowResponse:
    if product_repository.is_pioneer(phone):
        flow_type = 'pioneer'
        products = product_repository.products
        product_repository.add_client(phone)
    else:
        flow_type = 'repeater'
        products = []
    
    return FlowResponse(
        flow_type = flow_type,
        available_products = products
    )
