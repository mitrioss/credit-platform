
import pytest

from app.data_sources.user_repository import UserRepository


@pytest.fixture
def test_repo():
    repo = UserRepository()
    yield repo
    repo.data_user.clear()
    repo.next_id = 1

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
    ]

@pytest.fixture
def expected_product():
    return {
        'name': 'ConsumerLoan',
        'max_amount': 5_000_000,
        'term_days': 3650,
        'interest_rate_daily': '2.0',
    }
