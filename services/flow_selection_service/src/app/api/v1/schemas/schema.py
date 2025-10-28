
from common.schemas.product import Product
from common.types.enums import FlowType
from pydantic import BaseModel


class FlowResponse(BaseModel):
    flow_type: FlowType
    available_products: list[Product]
