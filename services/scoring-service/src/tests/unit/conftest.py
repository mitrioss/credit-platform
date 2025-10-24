from decimal import Decimal

import pytest
from common.schemas.product import Product
from common.schemas.user import User
from common.types.enums import EmploymentType, ProductNameType

from app.clients.data_service_client import DataServiceClient
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.external.kafka.producer import KafkaProducer
from app.services.scoring_service import ScoringService


@pytest.fixture
def mock_repo(mocker):
    """Асинхронный мок репозитория скоринга."""
    return mocker.AsyncMock()

@pytest.fixture
def mock_producer(mocker):
    """Асинхронный мок продюсера."""
    return mocker.AsyncMock(spec=KafkaProducer)

@pytest.fixture
def test_service(mock_repo, mock_producer):
    """ScoringService c замоканным репозиторием."""
    return ScoringService(repository=mock_repo, producer=mock_producer)

@pytest.fixture
def data_service_client():
    """Создаёт экземпляр DataServiceClient без вызова __init__.
    Используем __new__, чтобы не требовать base_url и headers
    """
    return DataServiceClient.__new__(DataServiceClient)

@pytest.fixture
def mock_client(mocker):
    """Мок для DataServiceClient"""
    return mocker.AsyncMock(spec=DataServiceClient)

@pytest.fixture
def repo(mock_client):
    """Репозиторий, использующий мок data-service клиента."""
    return DataServiceRepository(data_service_client=mock_client)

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
