from typing import Annotated

from common.schemas.user import PhoneStr
from pydantic import BaseModel, Field

from app.api.v1.schemas.loan_entry import LoanEntry, LoanEntryUpdate
from app.api.v1.schemas.profile import Profile


class UserDataRequest(BaseModel):
    phone: Annotated[
        PhoneStr,
        Field(
            description='Номер телефона пользователя',
            json_schema_extra={'example': '79990000001'},
        ),
    ]
    profile: Annotated[
        Profile | None,
        Field(description='Профиль пользователя (опционально)'),
    ] = None
    loan_entry: Annotated[
        LoanEntry | LoanEntryUpdate | None,
        Field(description='Информация о займе или обновление (опционально)'),
    ] = None


class UserDataResponse(BaseModel):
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
