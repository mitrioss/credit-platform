from typing import cast

from fastapi import Request

from app.services.data_service import DataService
from app.services.product_service import ProductService


def get_data_service(request: Request) -> DataService:
    """Возвращает `DataService`, сохранённый в State."""
    return cast(DataService, request.state.data_service)

def get_product_service(request: Request) -> ProductService:
    """Возвращает `ProductService`, сохранённый в State."""
    return cast(ProductService, request.state.product_service)
