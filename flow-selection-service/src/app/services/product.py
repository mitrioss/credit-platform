from app.api.v1.schemas.client import FlowResponse
from app.data_sources.product import ProductRepository, product_repository


def get_flow_for_phone(
        phone: str,
        repo_product: ProductRepository = product_repository
) -> FlowResponse:
    if repo_product.is_pioneer(phone):
        flow_type = 'pioneer'
        products = repo_product.products
        repo_product.add_client(phone)
    else:
        flow_type = 'repeater'
        products = []

    return FlowResponse(
        flow_type = flow_type,
        available_products = products
    )
