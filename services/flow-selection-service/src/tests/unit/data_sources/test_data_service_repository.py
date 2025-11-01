from decimal import Decimal

import pytest
from common.types.enums import FlowType, ProductNameType


@pytest.mark.asyncio
async def test_get_pioneer_products(mock_client, test_repo, sample_pioneer_products):
    mock_client.get_products.return_value = [
        {
            'name': ProductNameType.ConsumerLoan,
            'max_amount': 500000,
            'term_days': 365,
            'interest_rate_daily': Decimal('1.5'),
        },
        {
            'name': ProductNameType.QuickMoney,
            'max_amount': 200000,
            'term_days': 180,
            'interest_rate_daily': Decimal('2.0'),
        },
        {
            'name': ProductNameType.MicroLoan,
            'max_amount': 100000,
            'term_days': 90,
            'interest_rate_daily': Decimal('4.3'),
        },
    ]

    products = await test_repo.get_products(FlowType.pioneer)

    assert products == sample_pioneer_products

@pytest.mark.asyncio
async def test_get_repeater_products(mock_client, test_repo, sample_repeater_products):
    mock_client.get_products.return_value = [
        {
            'name': ProductNameType.PrimeCredit,
            'max_amount': 500000,
            'term_days': 365,
            'interest_rate_daily': Decimal('1.5'),
        },
        {
            'name': ProductNameType.AdvantagePlus,
            'max_amount': 200000,
            'term_days': 180,
            'interest_rate_daily': Decimal('2.0'),
        },
        {
            'name': ProductNameType.LoyaltyLoan,
            'max_amount': 100000,
            'term_days': 90,
            'interest_rate_daily': Decimal('4.3'),
        },
    ]

    products = await test_repo.get_products(FlowType.repeater)

    assert products == sample_repeater_products


@pytest.mark.asyncio
async def test_get_products_empty_list(mock_client, test_repo):
    mock_client.get_products.return_value = []

    result = await test_repo.get_products(FlowType.pioneer)

    assert result == []

@pytest.mark.asyncio
async def test_get_user_by_phone_found(mocker, mock_client, test_repo):
    phone = '79123456789'
    profile_data = {
        'age': 30,
        'monthly_income': 50000,
        'employment_type': 'full_time',
        'has_property': True,
    }
    mock_client.get_user_data = mocker.AsyncMock(return_value={'profile': profile_data})

    user = await test_repo.get_user_by_phone(phone)

    assert user is not None
    assert user.phone == phone
    assert user.age == 30
    assert user.monthly_income == 50000

@pytest.mark.asyncio
async def test_get_user_by_phone_not_found(mocker, mock_client, test_repo):
    phone = '79999999999'
    mock_client.get_user_data = mocker.AsyncMock(return_value=None)

    user = await test_repo.get_user_by_phone(phone)

    assert user is None
