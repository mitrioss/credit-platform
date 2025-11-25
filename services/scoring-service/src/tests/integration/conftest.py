from pathlib import Path

import pytest
import pytest_asyncio
from common.schemas.profile import Profile
from common.schemas.user import User
from common.types.enums import EmploymentType
from httpx import ASGITransport, AsyncClient

from app.api.depends import get_scoring_service
from app.config.rules_config import RulesConfig
from app.config_schema import Config
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.domain.repeater import RepeaterData
from app.external.kafka.producer import KafkaProducer
from app.service import create_app
from app.services.antifraud_service import AntifraudService
from app.services.scorer.history import HistoryScorer
from app.services.scorer.pioneer import PioneerScorer
from app.services.scorer.repeater import RepeaterScorer
from app.services.scoring_service import ScoringService

TESTS_DIR = Path(__file__).parent
CONFIG_PATH = TESTS_DIR.parent.parent / 'config' / 'test.yaml'
RULES_CONFIG = RulesConfig.load(
    Path(__file__).parent.parent.parent / 'app' / 'config' / 'rules'
)

@pytest.fixture
def mock_data_service_repo(mocker, test_user):
    """Мок-репозиторий, эмулирующий поведение DataServiceRepository."""
    repo = mocker.AsyncMock(spec=DataServiceRepository)

    async def get_user_data(phone: str):
        if phone == test_user.phone:
            profile = Profile(
                age=test_user.age,
                monthly_income=test_user.monthly_income,
                employment_type=test_user.employment_type,
                has_property=test_user.has_property,
            )
            return RepeaterData(profile=profile, history=[])
        return None

    repo.get_user_data =  mocker.AsyncMock(side_effect=get_user_data)
    repo.add_user = mocker.AsyncMock(return_value=None)
    repo.add_loan_record = mocker.AsyncMock(return_value=None)
    repo.add_user_with_loan = mocker.AsyncMock(return_value=None)

    return repo

@pytest.fixture
def mock_producer(mocker):
    return mocker.AsyncMock(spec=KafkaProducer)

@pytest.fixture
def mock_scoring_service(mocker, mock_data_service_repo, mock_producer):
    """Создаёт ProductService с замоканным репозиторием."""
    antifraud_service = mocker.AsyncMock(spec=AntifraudService)
    antifraud_service.check_pioneer.return_value = True
    antifraud_service.check_repeater.return_value = True

    history_scorer = HistoryScorer(RULES_CONFIG.repeater)
    pioneer_scorer = PioneerScorer(RULES_CONFIG.pioneer)
    repeater_scorer = RepeaterScorer(
        repeater_rules=RULES_CONFIG.repeater,
        history_scorer=history_scorer,
    )

    return ScoringService(
        repository=mock_data_service_repo,
        pioneer_scorer=pioneer_scorer,
        repeater_scorer=repeater_scorer,
        antifraud_service=antifraud_service,
        producer=mock_producer,
    )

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
