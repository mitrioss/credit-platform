import pytest
from common.types.enums import EmploymentType
from pydantic import ValidationError

from app.api.v1.schemas.user import User


@pytest.mark.parametrize('phone', [
    '',
    '19123456789',
    '712345678',
    '791234567890',
    '7abcdefghij',
])
def test_invalid_user_phones(phone):
    with pytest.raises(ValidationError):
        User(
            phone=phone,
            age=30,
            monthly_income=50_000,
            employment_type=EmploymentType.full_time,
            has_property=True
        )

def test_valid_phones():
    user = User(
        phone='79123456789',
        age=26,
        monthly_income=50000,
        employment_type=EmploymentType.full_time,
        has_property=True
    )
    assert user.phone == '79123456789'
