
from typing import Annotated
from pydantic import BaseModel, Field
from pydantic import Field
from pydantic import BaseModel, Field


PhoneStr =  Annotated[
        str,
        Field(
            min_length=11,
            max_length=11,
            pattern=r'^7\d{10}$',
            description='Номер телефона начиная с 7',  # noqa: RUF001
            json_schema_extra={"examples": ["79990000001"]}
        ),
    ]

class PhoneRequest(BaseModel):
    phone: PhoneStr

