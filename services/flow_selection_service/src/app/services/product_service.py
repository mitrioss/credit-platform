
from common.types.enums import FlowType

from app.api.v1.schemas.schema import FlowResponse
from app.data_sources.repositories.product_repository import ProductRepository


class ProductService:
    def __init__(self, product_repository: ProductRepository):
        self.product_repository = product_repository

    def get_products(self, phone: str) -> FlowResponse:
        if self.product_repository.get_user_by_phone(phone) is False:
            self.product_repository.add_user(phone)
            flow_type = FlowType.pioneer
            products = self.product_repository.get_pioneer_products()
        else:
            flow_type = FlowType.repeater
            products = self.product_repository.get_repeater_products()

        return FlowResponse(flow_type=flow_type, available_products=products)
