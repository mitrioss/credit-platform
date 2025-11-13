from pathlib import Path

import pytest
import pytest_asyncio
from common.schemas.user import User
from common.types.enums import EmploymentType
from httpx import ASGITransport, AsyncClient

from app.api.v1.routers.depends import get_scoring_service
from app.config.config import Config
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.external.kafka.producer import KafkaProducer
from app.service import create_app
from app.services.scoring_service import ScoringService

TESTS_DIR = Path(__file__).parent
CONFIG_PATH = TESTS_DIR.parent.parent / 'app' / 'config' / 'test.yaml'

@pytest.fixture
def mock_data_service_repo(mocker, test_user):
    """Мок-репозиторий, эмулирующий корректное поведение DataServiceRepository."""
    repo = mocker.AsyncMock(spec=DataServiceRepository)

    async def get_user_data(phone: str):
        if phone == test_user.phone:
            return (test_user, [])
        return None

    repo.get_user_data =  mocker.AsyncMock(side_effect=get_user_data)
    repo.add_user.return_value = mocker.AsyncMock(return_value=None)
    repo.add_loan_record.return_value = mocker.AsyncMock(return_value=None)

    return repo

@pytest.fixture
def mock_producer(mocker):
    return mocker.AsyncMock(spec=KafkaProducer)

@pytest.fixture
def mock_scoring_service(mock_data_service_repo, mock_producer):
    """Создаёт ProductService с замоканным репозиторием."""
    return ScoringService(repository=mock_data_service_repo, producer=mock_producer)

@pytest_asyncio.fixture
async def async_test_client(mock_scoring_service):
    """Асинхронный клиент для интеграционных тестов (через httpx.AsyncClient)."""
    config = Config.from_yaml(CONFIG_PATH)
    app = create_app(config)
    service = mock_scoring_service
    app.dependency_overrides[get_scoring_service] = lambda: service

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as client:
        yield client

@pytest.fixture
def test_user():
    return User(
        phone='79123456789',
        age=26,
        monthly_income=50000,
        employment_type=EmploymentType.full_time,
        has_property=True
    )

@pytest.fixture
def products_list():
    return [
        {
            'name': 'MicroLoan',
            'max_amount': 500_000,
            'term_days': 365,
            'interest_rate_daily': 0.5
        },
        {
            'name': 'QuickMoney',
            'max_amount': 1_000_000,
            'term_days': 180,
            'interest_rate_daily': 1.0
        },
        {
            'name': 'ConsumerLoan',
            'max_amount': 5_000_000,
            'term_days': 3650,
            'interest_rate_daily': 2.0
        },
        {
            'name': 'LoyaltyLoan',
            'max_amount': 500_000,
            'term_days': 365,
            'interest_rate_daily': 0.5
        },
        {
            'name': 'AdvantagePlus',
            'max_amount': 1_000_000,
            'term_days': 180,
            'interest_rate_daily': 1.0
        },
        {
            'name': 'PrimeCredit',
            'max_amount': 5_000_000,
            'term_days': 3650,
            'interest_rate_daily': 2.0
        },
    ]

@pytest.fixture
def expected_product():
    return {
        'name': 'ConsumerLoan',
        'max_amount': 5_000_000,
        'term_days': 3650,
        'interest_rate_daily': '2.0',
    }

@pytest.fixture
def expected_product_for_repeater():
    return {
        'name': 'PrimeCredit',
        'max_amount': 5_000_000,
        'term_days': 3650,
        'interest_rate_daily': '2.0',
    }


@pytest.fixture
def setup_health_dependencies(mocker, async_test_client):
    """Возвращает app c настроенными зависимостями для health checks."""
    app = async_test_client._transport.app

    def set_mocks(
            data_service_status: bool = True,
            kafka_status: bool = True,
    ):
        mock_scoring_service = mocker.AsyncMock()
        mock_repository = mocker.AsyncMock()
        mock_client = mocker.AsyncMock()

        if data_service_status:
            mock_client.get = mocker.AsyncMock(return_value=None)
        else:
            mock_client.get = mocker.AsyncMock(
                side_effect=ConnectionError('data-service недоступен')
            )
        mock_producer = mocker.AsyncMock()
        mock_producer.is_connected = mocker.AsyncMock(return_value=kafka_status)

        mock_repository.client = mock_client
        mock_scoring_service.repository = mock_repository
        mock_scoring_service.producer = mock_producer

        app.dependency_overrides[get_scoring_service] = lambda: mock_scoring_service

        return app

    return set_mocks
