from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
import pytest_asyncio
from common.schemas.loan import LoanEntry, LoanEntryUpdate
from common.schemas.product import Product
from common.schemas.profile import Profile
from common.types.enums import EmploymentType, ProductNameType, StatusType

from app.config_schema import Config, KafkaConfig
from app.services.data_service import DataService
from app.services.product_service import ProductService
from app.services.profile_snapshot_service import ProfileSnapshotService

TESTS_DIR = Path(__file__).parent
CONFIG_PATH = TESTS_DIR.parent / 'config' / 'test.yaml'

@pytest_asyncio.fixture
async def kafka_config():
    """Загружает KafkaConfig из тестового YAML."""
    config = Config.from_yaml(CONFIG_PATH)
    return KafkaConfig(
            host=config.kafka.host,
            port=config.kafka.port,
            session_timeout_ms=config.kafka.session_timeout_ms,
            retry_timeout_ms=config.kafka.retry_timeout_ms,
            topic=config.kafka.topic,
            group_id=config.kafka.group_id
    )


@pytest.fixture
def snapshot_repo(mocker):
    return mocker.AsyncMock()


@pytest.fixture
def snapshot_service(snapshot_repo):
    return ProfileSnapshotService(snapshot_repo)


@pytest.fixture
def mock_repo(mocker):
    """Возвращает асинхронный мок репозитория данных."""
    return mocker.AsyncMock()

@pytest.fixture
def mock_snapshot_service(mocker):
    """Мок сервиса snapshot'ов профиля."""
    return mocker.AsyncMock()

@pytest.fixture
def test_service(mock_repo, mock_snapshot_service):
    """Возвращает DataService для unit-тестов."""
    return DataService(
        data_repository=mock_repo, snapshot_service=mock_snapshot_service
    )

@pytest.fixture
def mock_data_service(mocker):
    return mocker.AsyncMock()

@pytest.fixture
def mock_product_repo(mocker):
    """Возвращает мок репозитория продуктов."""
    return mocker.AsyncMock()


@pytest.fixture
def product_service(mock_product_repo):
    """Сервис с подставленным мок-репозиторием."""
    return ProductService(product_repository=mock_product_repo)


@pytest.fixture
def snapshot_data():
    return {
    'id': 1,
    'profile_id': 10,
    'loan_id': 'loan-1',
    'age': 30,
    'monthly_income': 120_000,
    'employment_type': EmploymentType.full_time,
    'has_property': True,
    'snapshot_date': date(2024, 1, 15),
}


@pytest.fixture
def sample_products():
    """Возвращает список тестовых продуктов."""
    return [
        Product(
            name=ProductNameType.MicroLoan,
            max_amount=100000,
            term_days=30,
            interest_rate_daily=Decimal('2.5')
        ),
        Product(
            name=ProductNameType.QuickMoney,
            max_amount=200000,
            term_days=60,
            interest_rate_daily=Decimal('1.8')
        ),
    ]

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
