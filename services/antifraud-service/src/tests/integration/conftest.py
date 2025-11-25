from pathlib import Path

import pytest
import pytest_asyncio
from common.types.enums import EmploymentType
from httpx import ASGITransport, AsyncClient

from app.api.depends import get_antifraud_service, get_attempts_service
from app.config_schema import Config
from app.service import create_app
from app.services.antifraud_service import AntifraudService
from app.services.attempts_service import AttemptsService

TESTS_DIR = Path(__file__).parent
CONFIG_PATH = TESTS_DIR.parent.parent / 'config' / 'test.yaml'


@pytest.fixture
def mock_antifraud_service(mocker):
    return mocker.AsyncMock(spec=AntifraudService)

@pytest.fixture
def mock_attempts_service(mocker):
    return mocker.AsyncMock(spec=AttemptsService)


@pytest_asyncio.fixture
async def async_test_client(mock_antifraud_service, mock_attempts_service):
    """Асинхронный клиент для интеграционных тестов (через httpx.AsyncClient)."""

    config = Config.from_yaml(CONFIG_PATH)
    app = create_app(config)

    app.dependency_overrides[get_antifraud_service] = lambda: mock_antifraud_service
    app.dependency_overrides[get_attempts_service] = lambda: mock_attempts_service

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as client:
        yield client


@pytest.fixture
def setup_health_dependencies(mocker, async_test_client):
    """Возвращает app c настроенными зависимостями для health checks."""
    app = async_test_client._transport.app

    def set_mocks(
            data_service_status: bool = True,
            redis_status: bool = True,
    ):
        mock_antifraud_service = mocker.AsyncMock()
        mock_repository = mocker.AsyncMock()
        mock_client = mocker.AsyncMock()

        if data_service_status:
            mock_client.get = mocker.AsyncMock(return_value=None)
        else:
            mock_client.get = mocker.AsyncMock(
                side_effect=ConnectionError('data-service is unavailable')
            )
        mock_redis = mocker.AsyncMock()
        mock_redis.is_connected = mocker.AsyncMock(return_value=redis_status)

        mock_repository.client = mock_client
        mock_antifraud_service.repository = mock_repository
        mock_antifraud_service.redis = mock_redis

        mock_attempts = mocker.AsyncMock()
        mock_attempts.cache = mock_redis

        app.dependency_overrides[get_antifraud_service] = lambda: mock_antifraud_service
        app.dependency_overrides[get_attempts_service] = lambda: mock_attempts

        return app

    return set_mocks

@pytest.fixture
def pioneer_payload():
    return {
        'user_data': {
            'phone': '79990000001',
            'age': 25,
            'monthly_income': 100_000,
            'employment_type': EmploymentType.full_time,
            'has_property': True,
        }
    }

@pytest.fixture
def repeater_payload():
    return {
        'phone': '79990000005',
        'current_profile': {
            'age': 40,
            'monthly_income': 90_000,
            'employment_type': EmploymentType.full_time,
            'has_property': True,
        }
    }
