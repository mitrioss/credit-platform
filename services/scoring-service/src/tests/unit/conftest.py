from decimal import Decimal
from unittest.mock import MagicMock

import pytest
from common.schemas.product import Product
from common.types.enums import EmploymentType, ProductNameType

from app.api.v1.schemas.user import User
from app.data_sources.repositories.user_repository import UserRepository
from app.services.scoring_service import ScoringService


@pytest.fixture
def test_repo():
    return UserRepository()

@pytest.fixture
def mock_repo():
    return MagicMock()

@pytest.fixture
def test_service(mock_repo):
    return ScoringService(user_repository=mock_repo)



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
def test_product():
    return Product(
        name=ProductNameType.LoyaltyLoan,
        max_amount=50_000_00,
        term_days=60,
        interest_rate_daily=Decimal('1.8')
    )

@pytest.fixture
def products_list():
    return [
        Product(
            name=ProductNameType.MicroLoan,
            max_amount=500_000,
            term_days=365,
            interest_rate_daily=Decimal('0.5')),
        Product(
            name=ProductNameType.QuickMoney,
            max_amount=1_000_000,
            term_days=180,
            interest_rate_daily=Decimal('1.0')),
        Product(
            name=ProductNameType.ConsumerLoan,
            max_amount=5_000_000,
            term_days=3650,
            interest_rate_daily=Decimal('2.0')),
        Product(
            name=ProductNameType.LoyaltyLoan,
            max_amount=500_000,
            term_days=365,
            interest_rate_daily=Decimal('0.5')),
        Product(
            name=ProductNameType.AdvantagePlus,
            max_amount=1_000_000,
            term_days=180,
            interest_rate_daily=Decimal('1.0')),
        Product(
            name=ProductNameType.PrimeCredit,
            max_amount=5_000_000,
            term_days=3650,
            interest_rate_daily=Decimal('2.0')),
    ]
