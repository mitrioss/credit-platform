from typing import Annotated

from common.schemas.loan import LoanEntry, LoanEntryUpdate
from common.schemas.user import PhoneStr
from common.schemas.profile  import Profile
from pydantic import BaseModel, Field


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
        LoanEntry| LoanEntryUpdate | None,
        Field(description='Информация о займе или обновление (опционально)'),
    ] = None
