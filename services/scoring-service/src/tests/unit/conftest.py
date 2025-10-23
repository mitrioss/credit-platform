"""Общие фикстуры для модульных тестов scoring-сервиса."""

from decimal import Decimal

import pytest
from common.exceptions.exception import (
    ClientConnectionError,
    ClientHttpError,
    DataServiceUnavailableError,
    UserNotFoundError,
)
from common.schemas.product import Product
from common.schemas.user import User
from common.types.enums import EmploymentType, ProductNameType

from app.clients.data_service_client import DataServiceClient
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.services.scoring_service import ScoringService


@pytest.fixture
def mock_repo(mocker):
    """Асинхронный мок репозитория скоринга."""
    return mocker.AsyncMock()

@pytest.fixture
def test_service(mock_repo):
    """ScoringService c замоканным репозиторием."""
    return ScoringService(repository=mock_repo)

@pytest.fixture
def mock_client(mocker):
    """Мок для DataServiceClient"""
    return mocker.AsyncMock(spec=DataServiceClient)


@pytest.fixture
def repo(mock_client):
    """Репозиторий, использующий мок data-service клиента."""
    return DataServiceRepository(data_service_client=mock_client)

@pytest.mark.asyncio
async def test_get_user_data_success(mocker):
    client = DataServiceClient.__new__(DataServiceClient)
    mocker.patch.object(client, 'get', return_value={'phone': '79123456789', 'profile': {'age': 25}})

    result = await client.get_user_data('79123456789')
    assert result['profile']['age'] == 25


@pytest.mark.asyncio
async def test_get_user_data_not_found(mocker):
    client = DataServiceClient.__new__(DataServiceClient)
    mocker.patch.object(client, 'get', side_effect=ClientHttpError(404, 'Not Found'))

    with pytest.raises(UserNotFoundError):
        await client.get_user_data('79123456789')


@pytest.mark.asyncio
async def test_get_user_data_http_error(mocker):
    client = DataServiceClient.__new__(DataServiceClient)
    mocker.patch.object(client, 'get', side_effect=ClientHttpError(500, 'Server Error'))

    with pytest.raises(DataServiceUnavailableError):
        await client.get_user_data('79123456789')


@pytest.mark.asyncio
async def test_get_user_data_connection_error(mocker):
    client = DataServiceClient.__new__(DataServiceClient)
    mocker.patch.object(client, 'get', side_effect=ClientConnectionError('Connection failed'))

    with pytest.raises(DataServiceUnavailableError):
        await client.get_user_data('79123456789')

@pytest.fixture
def test_user():
    """Тестовый пользователь с валидными данными профиля."""
    return User(
        phone='79123456789',
        age=26,
        monthly_income=50_000,
        employment_type=EmploymentType.full_time,
        has_property=True
    )

@pytest.fixture
def test_product():
    """Продукт для проверки расчётов и валидаций."""
    return Product(
        name=ProductNameType.LoyaltyLoan,
        max_amount=50_000_00,
        term_days=60,
        interest_rate_daily=Decimal('1.8')
    )

@pytest.fixture
def products_list():
    """Набор продуктов, используемый в тестах скоринга."""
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
