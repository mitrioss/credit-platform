from typing import Annotated

from pydantic import BaseModel, Field

from app.api.v1.schemas.product import Product


class PhoneRequest(BaseModel):
    phone: Annotated[
        str,
        Field(
            min_length=11,
            max_length=11,
            pattern=r'^7\d{10}$',
            description='Номер телефона начиная с 7' # noqa: RUF001
        )
    ]

class FlowResponse(BaseModel):
    flow_type: str
    available_products: list[Product]
