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

from app.api.v1.routers.depends import get_data_service, get_product_service
from app.config.config import Config
from app.data_sources.models.base import Base
from app.data_sources.models.profile import Profile as ProfileORM
from app.data_sources.repositories.populate_repository import populate_products
from app.data_sources.repositories.postgres_repository import PostgresRepository
from app.data_sources.repositories.product_repository import ProductRepository
from app.service import create_app
from app.services.data_service import DataService
from app.services.product_service import ProductService

TESTS_DIR = Path(__file__).parent
CONFIG_PATH = TESTS_DIR.parent.parent / 'app' / 'config' / 'test.yaml'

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

@pytest_asyncio.fixture
async def async_test_client(real_data_repository):
    """Асинхронный клиент для интеграционных тестов (через httpx.AsyncClient)."""
    config = Config.from_yaml(CONFIG_PATH)
    app = create_app(config)

    service = DataService(real_data_repository)
    app.dependency_overrides[get_data_service] = lambda: service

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
def profile_orm():
    return ProfileORM(
        phone='79123456789',
        age=25,
        monthly_income=10_000,
        employment_type=EmploymentType.freelance.value,
        has_property=False,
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
