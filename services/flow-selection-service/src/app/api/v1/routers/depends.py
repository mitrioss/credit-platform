from typing import cast

from fastapi import Request

from app.services.product_service import ProductService


def get_product_service(request: Request) -> ProductService:
    return cast(ProductService, request.state.product_service)
