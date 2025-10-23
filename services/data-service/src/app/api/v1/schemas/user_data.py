from typing import Annotated

from common.schemas.loan import LoanEntry
from common.schemas.profile import Profile
from common.schemas.user import PhoneStr
from pydantic import BaseModel, Field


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
