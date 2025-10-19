import pytest
from pydantic import ValidationError

from app.api.v1.schemas.client import PhoneRequest


@pytest.mark.parametrize('phone', [
    '',
    '19123456789',
    '712345678',
    '791234567890',
    '7abcdefghij',
])
def test_invalid_phones(phone):
    with pytest.raises(ValidationError):
        PhoneRequest(phone=phone)

@pytest.mark.parametrize('phone', [
    '79123456789'
])
def test_valid_phones(phone):
    obj = PhoneRequest(phone=phone)
    assert obj.phone == phone
