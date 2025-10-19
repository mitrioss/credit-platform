
from common.schemas.product import Product

from app.data_sources.product import ProductRepository, product_repository


def get_flow_for_phone(
    phone: str, repo_product: ProductRepository = product_repository
) -> tuple[str, list[Product]]:
    if repo_product.is_pioneer(phone):
        flow_type = 'pioneer'
        products = repo_product.products
    else:
        flow_type = 'repeater'
        products = []

    return flow_type, products
