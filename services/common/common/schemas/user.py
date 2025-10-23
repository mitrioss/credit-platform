
from typing import Annotated
from pydantic import BaseModel, Field

from common.types.enums import EmploymentType

    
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


class User(BaseModel):
    phone: PhoneStr
    age: Annotated[
        int,
        Field(
            gt=0,
            description='Возраст пользователя',
            json_schema_extra={'examples': [26, 47]},
        ),
    ]
    monthly_income: Annotated[
        int,
        Field(
            ge=0,
            description='Ежемесячный доход пользователя в рублях',
            json_schema_extra={'examples': [100_000, 2_300_000]},
        ),
    ]
    employment_type: Annotated[
        EmploymentType,
        Field(
            description='Тип занятости пользователя',
            json_schema_extra={'example': EmploymentType.full_time},
        ),
    ]
    has_property: Annotated[
        bool,
        Field(
            description='Наличие недвижимости у пользователя',
            json_schema_extra={'example': True},
        ),
    ]
