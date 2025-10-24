from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
import pytest_asyncio
from common.schemas.loan import LoanEntry, LoanEntryUpdate
from common.schemas.profile import Profile
from common.types.enums import EmploymentType, ProductNameType, StatusType
from httpx import ASGITransport, AsyncClient

from app.api.v1.routers.depends import get_data_service
from app.config.config import Config, KafkaConfig
from app.data_sources.repositories.data_repository import (
    DataRepository,
)
from app.service import create_app
from app.services.data_service import DataService

TESTS_DIR = Path(__file__).parent
CONFIG_PATH = TESTS_DIR.parent / 'app' / 'config' / 'test.yaml'


@pytest_asyncio.fixture
async def kafka_config():
    config = Config.from_yaml(CONFIG_PATH)
    kafka_config = KafkaConfig(
            host=config.kafka.host,
            port=config.kafka.port,
            session_timeout_ms=config.kafka.session_timeout_ms,
            retry_timeout_ms=config.kafka.retry_timeout_ms,
            topic=config.kafka.topic,
            group_id=config.kafka.group_id
    )
    return kafka_config

@pytest_asyncio.fixture
async def test_repo() -> DataRepository:
    """Возвращает чистый in-memory репозиторий DataRepository для unit-тестов."""
    return DataRepository()

@pytest.fixture
def mock_repo(mocker):
    """Возвращает асинхронный мок репозитория данных."""
    return mocker.AsyncMock()

@pytest_asyncio.fixture
async def real_data_repository() -> DataRepository:
    """Создаёт реальный in-memory репозиторий и заполняет тестовыми данными."""
    return  DataRepository()

@pytest.fixture
def test_service(mock_repo):
    """Возвращает DataService для unit-тестов."""
    return DataService(data_repository=mock_repo)

@pytest.fixture
def mock_data_service(real_data_repository):
    """Фабрика моков DataService с возможностью подменить репозиторий."""
    def _make_service(repository=None) -> DataService:
        return DataService(data_repository=repository or real_data_repository)
    return _make_service

@pytest_asyncio.fixture
async def async_test_client(mock_data_service):
    """Асинхронный клиент для интеграционных тестов (через httpx.AsyncClient)."""
    config = Config.from_yaml(CONFIG_PATH)
    app = create_app(config)
    service = mock_data_service()
    app.dependency_overrides[get_data_service] = lambda: service

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as client:
        yield client


@pytest.fixture
def test_phone():
    """Возвращает тестовый номер телефона пользователя."""
    return '79123456789'

@pytest.fixture
def test_profile():
    """Возвращает профиля пользователя."""
    return Profile(
        age=28,
        monthly_income=10_000_00,
        employment_type=EmploymentType.full_time,
        has_property=True
    )

@pytest.fixture
def test_profile_updated():
    """Возвращает обновлённый профиль пользователя."""
    return Profile(
        age=30,
        monthly_income=12_000_00,
        employment_type=EmploymentType.freelance,
        has_property=False
    )

@pytest.fixture
def test_loan_entry():
    """Возвращает новой записи займа."""
    return LoanEntry(
        loan_id='loan_20250915_001',
        product_name=ProductNameType.MicroLoan,
        amount=50_000_00,
        issue_date=date(2025, 9, 15),
        term_days=30,
        interest_rate_daily = Decimal('17.6'),
        status=StatusType.open,
        close_date=None
    )

@pytest.fixture
def test_loan_entry_updated():
    """Возвращает обновлённую запись займа."""
    return LoanEntryUpdate(
        loan_id='loan_20250915_001',
        status=StatusType.closed,
        close_date=date(2025, 10, 10)
    )
