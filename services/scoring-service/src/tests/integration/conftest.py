import pytest
from common.types.enums import EmploymentType
from fastapi.testclient import TestClient

from app.api.v1.routers.scoring_router import get_user_repository
from app.api.v1.schemas.user import User
from app.data_sources.repositories.user_repository import UserRepository
from app.service import app


@pytest.fixture
def test_repo():
    return UserRepository()

@pytest.fixture
def test_client(test_repo):
    app.dependency_overrides[get_user_repository] = lambda: test_repo

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()

@pytest.fixture
def test_user():
    return {
        'phone': '79123456789',
        'age': 26,
        'monthly_income': 50000,
        'employment_type': 'full_time',
        'has_property': True
    }

@pytest.fixture
def test_user_schema():
    return User(
        phone='79123456789',
        age=26,
        monthly_income=50000,
        employment_type=EmploymentType.full_time,
        has_property=True
    )

@pytest.fixture
def products_list():
    return [
        {
            'name': 'MicroLoan',
            'max_amount': 500_000,
            'term_days': 365,
            'interest_rate_daily': 0.5
        },
        {
            'name': 'QuickMoney',
            'max_amount': 1_000_000,
            'term_days': 180,
            'interest_rate_daily': 1.0
        },
        {
            'name': 'ConsumerLoan',
            'max_amount': 5_000_000,
            'term_days': 3650,
            'interest_rate_daily': 2.0
        },
        {
            'name': 'LoyaltyLoan',
            'max_amount': 500_000,
            'term_days': 365,
            'interest_rate_daily': 0.5
        },
        {
            'name': 'AdvantagePlus',
            'max_amount': 1_000_000,
            'term_days': 180,
            'interest_rate_daily': 1.0
        },
        {
            'name': 'PrimeCredit',
            'max_amount': 5_000_000,
            'term_days': 3650,
            'interest_rate_daily': 2.0
        },
    ]

@pytest.fixture
def expected_product():
    return {
        'name': 'ConsumerLoan',
        'max_amount': 5_000_000,
        'term_days': 3650,
        'interest_rate_daily': '2.0',
    }

@pytest.fixture
def expected_product_for_repeater():
    return {
        'name': 'PrimeCredit',
        'max_amount': 5_000_000,
        'term_days': 3650,
        'interest_rate_daily': '2.0',
    }
