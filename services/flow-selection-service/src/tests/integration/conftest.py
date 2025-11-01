from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.api.v1.routers.depends import get_product_service
from app.clients.data_service_client import DataServiceClient
from app.config.config import Config
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.external.redis.client import RedisClient
from app.service import create_app
from app.services.product_service import ProductService

TESTS_DIR = Path(__file__).parent
CONFIG_PATH = TESTS_DIR.parent.parent / 'app' / 'config' / 'test.yaml'

@pytest.fixture
def mock_data_service_client(mocker):
    """Мок внешнего клиента DataService (API вызовы)."""
    return mocker.AsyncMock(spec=DataServiceClient)


@pytest.fixture
def mock_cache(mocker):
    """Мок Redis-клиента."""
    return mocker.AsyncMock(spec=RedisClient)


@pytest.fixture
def product_service(mock_data_service_client, mock_cache):
    """Создаёт ProductService с репозиторием и замоканными внешними зависимостями."""
    repo = DataServiceRepository(data_service_client=mock_data_service_client)
    return ProductService(repository=repo, cache=mock_cache)


@pytest_asyncio.fixture
async def async_test_client(product_service):
    """Асинхронный HTTP-клиент с реальным приложением и замоканными зависимостями."""
    config = Config.from_yaml(CONFIG_PATH)
    app = create_app(config)
    app.dependency_overrides[get_product_service] = lambda: product_service

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as client:
        yield client
