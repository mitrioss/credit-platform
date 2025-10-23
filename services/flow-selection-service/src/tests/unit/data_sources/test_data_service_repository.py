import pytest

from app.data_sources.repositories.data_service_repository import DataServiceRepository


def test_get_pioneer_products(repo, sample_pioneer_products):
    products = repo.get_pioneer_products()
    assert products == sample_pioneer_products


def test_get_repeater_products(repo, sample_repeater_products):
    products = repo.get_repeater_products()
    assert products == sample_repeater_products


def test_get_pioneer_products_empty(mocker):
    repo = DataServiceRepository(data_service_client=mocker.AsyncMock())
    assert repo.get_pioneer_products() == []


def test_get_repeater_products_empty(mocker):
    repo = DataServiceRepository(data_service_client=mocker.AsyncMock())
    assert repo.get_repeater_products() == []

@pytest.mark.asyncio
async def test_get_user_by_phone_found(mocker, repo, mock_client):
    phone = '79123456789'
    profile_data = {
        'age': 30,
        'monthly_income': 50000,
        'employment_type': 'full_time',
        'has_property': True,
    }
    mock_client.get_user_data = mocker.AsyncMock(return_value={'profile': profile_data})

    user = await repo.get_user_by_phone(phone)

    assert user is not None
    assert user.phone == phone
    assert user.age == 30
    assert user.monthly_income == 50000


@pytest.mark.asyncio
async def test_get_user_by_phone_not_found(mocker, repo, mock_client):
    phone = '79999999999'
    mock_client.get_user_data = mocker.AsyncMock(return_value=None)

    user = await repo.get_user_by_phone(phone)

    assert user is None
