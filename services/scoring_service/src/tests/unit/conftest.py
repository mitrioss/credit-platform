from decimal import Decimal

import pytest
from common.schemas.product import Product

from app.api.v1.schemas.user import EmploymentType, User
from app.data_sources.user_repository import UserRepository


@pytest.fixture
def test_repo():
    return UserRepository()

@pytest.fixture
def test_user():
    return User(
        phone='79123456789',
        age=26,
        monthly_income=50_000,
        employment_type=EmploymentType.full_time,
        has_property=True
    )

@pytest.fixture
def products_list():
    return [
        Product(
            name='MicroLoan',
            max_amount=500_000,
            term_days=365,
            interest_rate_daily=Decimal('0.5')),
        Product(
            name='QuickMoney',
            max_amount=1_000_000,
            term_days=180,
            interest_rate_daily=Decimal('1.0')),
        Product(
            name='ConsumerLoan',
              max_amount=5_000_000,
              term_days=3650,
              interest_rate_daily=Decimal('2.0')),
    ]
