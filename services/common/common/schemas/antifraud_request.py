
from common.schemas.profile import Profile
from common.schemas.user import PhoneStr, User
from pydantic import BaseModel, Field


class PioneerRequest(BaseModel):
    user_data: User = Field(
        description='Данные профиля пользователя',
        json_schema_extra={
            'example': {
                'phone': '79990000001',
                'age': 32,
                'monthly_income': 15_000_00,
                'employment_type': 'full_time',
                'has_property': True,
            }
        },
    )


class RepeaterRequest(BaseModel):
    phone: PhoneStr = Field(
        description='Номер телефона клиента (в формате 7XXXXXXXXXX)',
        json_schema_extra={'example': '79990000001'},
    )
    current_profile: Profile = Field(
        description='Профиль пользователя',
        json_schema_extra={
            'example': {
                'age': 34,
                'monthly_income': 23_000_00,
                'employment_type': 'full_time',
                'has_property': False,
            }
        },
    )
