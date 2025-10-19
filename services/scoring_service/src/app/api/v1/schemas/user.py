from enum import Enum
from typing import Annotated

from common.schemas.product import Product
from pydantic import BaseModel, Field


class EmploymentType(str, Enum):
    freelance = 'freelance'
    full_time = 'full_time'
    jobless = 'jobless'


class User(BaseModel):
    phone: Annotated[
        str,
        Field(
            min_length=11,
            max_length=11,
            pattern=r'^7\d{10}$',
            description='Номер телефона начиная с 7',  # noqa: RUF001
        ),
    ]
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
            description='Наличие недвижимости у пользователя',  # noqa: RUF001
            json_schema_extra={'example': True},
        ),
    ]


class UserRequest(BaseModel):
    user: User
    products: list[Product]
