import os
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
import pytest_asyncio
from common.schemas.loan import LoanEntry, LoanEntryUpdate
from common.schemas.profile import Profile
from common.types.enums import EmploymentType, ProductNameType, StatusType
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.depends import (
    get_consumer,
    get_data_service,
    get_product_service,
    get_snapshot_service,
)
from app.config_schema import Config
from app.data_sources.models.base import Base
from app.data_sources.repositories.populate_repository import populate_products
from app.data_sources.repositories.product_repository import ProductRepository
from app.data_sources.repositories.profile_snapshot_repository import (
    ProfileSnapshotRepository,
)
from app.data_sources.repositories.user_repository import PostgresRepository
from app.service import create_app
from app.services.data_service import DataService
from app.services.product_service import ProductService
from app.services.profile_snapshot_service import ProfileSnapshotService

TESTS_DIR = Path(__file__).parent
CONFIG_PATH = TESTS_DIR.parent.parent / 'config' / 'test.yaml'

@pytest.fixture(scope='session')
def test_postgres_url():
    """Подключение к тестовой БД Postgres (порт 5433 из docker-compose)."""
    url = os.getenv('DATABASE_URL_TESTS')
    if url:
        return url
    raise RuntimeError(
        'Подними postgres-tests и сделай export DATABASE_URL_TESTS=postgresql://...'
    )

@pytest_asyncio.fixture(scope='function')
async def test_engine(test_postgres_url):
    """Создаёт новый движок для каждого теста (исключает конфликт asyncpg)."""
    engine = create_async_engine(test_postgres_url, echo=False, future=True)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(scope='function')
async def test_session_maker(test_engine):
    """Sessionmaker, связанный с конкретным engine."""
    return async_sessionmaker(test_engine, expire_on_commit=False)

@pytest_asyncio.fixture(scope='function')
async def real_data_repository(test_session_maker):
    """Реальный репозиторий для каждого теста."""
    yield PostgresRepository(test_session_maker)

@pytest_asyncio.fixture(scope='function')
async def real_snapshot_repository(test_session_maker):
    """Репозиторий snapshot'ов профиля."""
    yield ProfileSnapshotRepository(test_session_maker)

@pytest_asyncio.fixture
async def async_test_client(real_data_repository, real_snapshot_repository):
    """Асинхронный клиент для интеграционных тестов (через httpx.AsyncClient)."""
    config = Config.from_yaml(CONFIG_PATH)
    app = create_app(config)

    snapshot_service = ProfileSnapshotService(real_snapshot_repository)
    service = DataService(real_data_repository, snapshot_service)
    app.dependency_overrides[get_data_service] = lambda: service
    app.dependency_overrides[get_snapshot_service] = lambda: snapshot_service

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as client:
        yield client

@pytest_asyncio.fixture
async def real_product_repository(test_session_maker):
    """Реальный репозиторий продуктов."""
    yield ProductRepository(test_session_maker)


@pytest_asyncio.fixture
async def async_test_client_with_products(real_product_repository, test_session_maker):
    """HTTP-клиент с предзаполненными продуктами."""
    config = Config.from_yaml(CONFIG_PATH)
    app = create_app(config)

    service = ProductService(real_product_repository)
    app.dependency_overrides[get_product_service] = lambda: service

    await populate_products(test_session_maker)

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
        overdue=False,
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

@pytest.fixture
def setup_health_dependencies(mocker, async_test_client):
    """Возвращает app c настроенными зависимостями для health checks."""
    app = async_test_client._transport.app

    def set_mocks(
        postgres_status: bool = True,
        kafka_status: bool = True,
    ):
        """ Настраивает моки для health check тестов."""
        mock_service = mocker.AsyncMock()
        mock_repo = mocker.AsyncMock()

        if postgres_status:
            mock_repo.check_connection = mocker.AsyncMock(return_value=True)
        else:
            mock_repo.check_connection = mocker.AsyncMock(
                side_effect=ConnectionError('PostgreSQL is unavailable ')
            )

        mock_service.data_repository = mock_repo

        mock_consumer = mocker.AsyncMock()
        mock_consumer.is_connected = mocker.AsyncMock(return_value=kafka_status)

        app.dependency_overrides[get_data_service] = lambda: mock_service
        app.dependency_overrides[get_consumer] = lambda: mock_consumer

        return app

    return set_mocks
