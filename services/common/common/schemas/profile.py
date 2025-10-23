from typing import Annotated

from common.types.enums import EmploymentType
from pydantic import BaseModel, Field


class Profile(BaseModel):
    age: Annotated[
        int,
        Field(
            gt=0,
            lt=120,
            description='Возраст пользователя',
            json_schema_extra={'examples': [26, 47]},
        ),
    ]
    monthly_income: Annotated[
        int,
        Field(
            gt=0,
            description='Ежемесячный доход пользователя в копейках',
            json_schema_extra={'examples': [100_000_000, 70_000_00]},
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
