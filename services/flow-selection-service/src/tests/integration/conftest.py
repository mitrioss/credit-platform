"""Общие фикстуры для интеграционных тестов сервиса подбора продуктов."""

from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.api.v1.routers.depends import get_product_service
from app.config.config import Config
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.data_sources.repositories.default_products import (
    PIONEER_DEFAULT_PRODUCTS,
    REPEATER_DEFAULT_PRODUCTS,
)
from app.service import create_app
from app.services.product_service import ProductService

TESTS_DIR = Path(__file__).parent
CONFIG_PATH = TESTS_DIR.parent.parent / 'app' / 'config' / 'test.yaml'

@pytest.fixture
def mock_data_service_repo(mocker):
    """Возвращает замоканный репозиторий сервиса данных."""
    repo = mocker.AsyncMock(spec=DataServiceRepository)
    repo.get_pioneer_products.return_value = PIONEER_DEFAULT_PRODUCTS
    repo.get_repeater_products.return_value = REPEATER_DEFAULT_PRODUCTS
    repo.get_user_by_phone.return_value = None
    return repo


@pytest.fixture
def mock_product_service(mock_data_service_repo):
    """Создаёт ProductService с замоканным репозиторием."""
    return ProductService(repository=mock_data_service_repo)

@pytest_asyncio.fixture
async def async_test_client(mock_product_service):
    """Асинхронный клиент для интеграционных тестов."""
    config = Config.from_yaml(CONFIG_PATH)
    app = create_app(config)
    service = mock_product_service
    app.dependency_overrides[get_product_service] = lambda: service

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as client:
        yield client


@pytest.fixture
def pioneer_expected_products():
    """Фикстура с ожидаемыми продуктами для `pioneer`."""
    return [
        {
            'name': p.name,
            'max_amount': p.max_amount,
            'term_days': p.term_days,
            'interest_rate_daily': str(p.interest_rate_daily),
        }
        for p in PIONEER_DEFAULT_PRODUCTS
    ]


@pytest.fixture
def repeater_expected_products():
    """Фикстура с ожидаемыми продуктами для `repeater`."""
    return [
        {
            'name': p.name,
            'max_amount': p.max_amount,
            'term_days': p.term_days,
            'interest_rate_daily': str(p.interest_rate_daily),
        }
        for p in REPEATER_DEFAULT_PRODUCTS
    ]
