from decimal import Decimal

import httpx
import pytest
import pytest_asyncio
from common.schemas.product import Product
from common.types.enums import ProductNameType

from app.clients.data_service_client import DataServiceClient
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.services.product_service import ProductService


@pytest.fixture
def mock_session(mocker):
    """Возвращает мок httpx.AsyncClient, чтобы избежать реальных HTTP-запросов."""
    return mocker.AsyncMock(spec=httpx.AsyncClient)

@pytest.fixture
def test_client(mock_session):
    """Создаёт экземпляр Client с замоканным httpx.AsyncClient для теста data-client."""
    return DataServiceClient(
        base_url='http://test',
        timeout=5,
        retries=2,
        retry_delay=0.01,
        session=mock_session,
    )


@pytest.fixture
def mock_client(mocker):
    """Возвращает мок для DataServiceClient."""
    return mocker.AsyncMock()

@pytest.fixture
def test_repo(mock_client):
    """Возвращает тестовый экземпляр DataServiceRepository."""
    return DataServiceRepository(data_service_client=mock_client)

@pytest_asyncio.fixture
async def test_service(mocker):
    """Создаёт ProductService с замоканным репозиторием."""
    mock_repo = mocker.Mock()
    mock_cache = mocker.Mock()
    return ProductService(repository=mock_repo, cache=mock_cache)


@pytest.fixture
def test_phone():
    """Возвращает тестовый номер телефона пользователя."""
    return '79123456789'


@pytest.fixture
def sample_pioneer_products():
    """Возвращает список тестовых продуктов для новых клиентов (pioneer)."""
    return [
        Product(
            name=ProductNameType.ConsumerLoan,
            max_amount=500000,
            term_days=365,
            interest_rate_daily=Decimal('1.5'),
        ),
        Product(
            name=ProductNameType.QuickMoney,
            max_amount=200000,
            term_days=180,
            interest_rate_daily=Decimal('2.0'),
        ),
        Product(
            name=ProductNameType.MicroLoan,
            max_amount=100000,
            term_days=90,
            interest_rate_daily=Decimal('4.3'),
        ),
    ]


@pytest.fixture
def sample_repeater_products():
    """Возвращает список тестовых продуктов для повторных клиентов (repeater)."""
    return [
        Product(
            name=ProductNameType.PrimeCredit,
            max_amount=500000,
            term_days=365,
            interest_rate_daily=Decimal('1.5'),
        ),
        Product(
            name=ProductNameType.AdvantagePlus,
            max_amount=200000,
            term_days=180,
            interest_rate_daily=Decimal('2.0'),
        ),
        Product(
            name=ProductNameType.LoyaltyLoan,
            max_amount=100000,
            term_days=90,
            interest_rate_daily=Decimal('4.3'),
        ),
    ]
