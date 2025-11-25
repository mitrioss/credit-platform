from datetime import date
from typing import Annotated

from common.schemas.loan import LoanEntry
from common.schemas.profile import Profile
from common.schemas.user import PhoneStr
from common.types.enums import EmploymentType
from pydantic import BaseModel, Field


class UserDataResponse(BaseModel):
    """Ответ API с данными пользователя и историей его займов."""
    phone: Annotated[
        PhoneStr,
        Field(
            description='Номер телефона пользователя',
        ),
    ]
    profile: Annotated[
        Profile,
        Field(description='Профиль пользователя'),
    ]
    history: Annotated[
        list[LoanEntry],
        Field(description='История займов пользователя'),
    ] = []


class ProfileSnapshot(BaseModel):
    id: int
    profile_id: int
    loan_id: Annotated[
        str,
        Field(
            description='Уникальный идентификатор займа',
            json_schema_extra={'examples': ['loan_20251020_001']},
        ),
    ]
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

    snapshot_date: date
