from typing import Annotated

from common.schemas.product import Product
from pydantic import BaseModel, Field


class PhoneRequest(BaseModel):
    phone: Annotated[
        str,
        Field(
            min_length=11,
            max_length=11,
            pattern=r'^7\d{10}$',
            description='Номер телефона начиная с 7',  # noqa: RUF001
        ),
    ]


class FlowResponse(BaseModel):
    flow_type: str
    available_products: list[Product]
