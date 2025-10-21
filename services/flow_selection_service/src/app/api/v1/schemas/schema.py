
from common.schemas.product import Product
from common.schemas.user import PhoneStr
from common.types.flow import FlowType
from pydantic import BaseModel


class FlowResponse(BaseModel):
    flow_type: FlowType
    available_products: list[Product]


class PhoneRequest(BaseModel):
    phone: PhoneStr
