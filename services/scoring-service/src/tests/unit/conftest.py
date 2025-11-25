from decimal import Decimal

import pytest
from common.schemas.product import Product
from common.schemas.profile import Profile
from common.schemas.user import User
from common.types.enums import EmploymentType, ProductNameType

from app.config.rules_config import (
    PioneerRules,
    ProductRule,
    RangePoints,
    RepeaterRules,
)
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.external.clients.antifraud_service_client import AntifraudServiceClient
from app.external.clients.data_service_client import DataServiceClient
from app.external.kafka.producer import KafkaProducer
from app.services.antifraud_service import AntifraudService
from app.services.scorer.history import HistoryScorer
from app.services.scorer.pioneer import PioneerScorer
from app.services.scorer.repeater import RepeaterScorer
from app.services.scoring_service import ScoringService


@pytest.fixture
def mock_repo(mocker):
    """Асинхронный мок репозитория скоринга."""
    return mocker.AsyncMock()

@pytest.fixture
def mock_producer(mocker):
    """Асинхронный мок продюсера."""
    return mocker.AsyncMock(spec=KafkaProducer)


@pytest.fixture
def mock_pioneer_scorer(mocker):
    """Мок pioneer scorer."""
    scorer = mocker.Mock(spec=PioneerScorer)

    default_product = Product(
        name=ProductNameType.MicroLoan,
        max_amount=50_000,
        term_days=30,
        interest_rate_daily=Decimal('1.0'),
    )

    def select_product_side_effect(_user, products):
        return default_product if products else None

    scorer.score_and_select_product = mocker.Mock(
        side_effect=select_product_side_effect
    )
    return scorer


@pytest.fixture
def mock_repeater_scorer(mocker):
    """Мок repeater scorer."""
    scorer = mocker.Mock(spec=RepeaterScorer)
    scorer.score_and_select_product = mocker.Mock()
    return scorer


@pytest.fixture
def mock_antifraud_service(mocker):
    """Асинхронный мок antifraud_service."""
    service = mocker.AsyncMock(spec=AntifraudService)
    service.check_pioneer.return_value = True
    service.check_repeater.return_value = True
    return service


@pytest.fixture
def test_service(
    mock_repo,
    mock_producer,
    mock_pioneer_scorer,
    mock_repeater_scorer,
    mock_antifraud_service
):
    """ScoringService c замоканным репозиторием."""
    return ScoringService(
        repository=mock_repo,
        pioneer_scorer=mock_pioneer_scorer,
        repeater_scorer=mock_repeater_scorer,
        antifraud_service=mock_antifraud_service,
        producer=mock_producer,
    )

@pytest.fixture
def data_service_client():
    """Создаёт экземпляр DataServiceClient без вызова __init__.
    Используем __new__, чтобы не требовать base_url и headers
    """
    return DataServiceClient.__new__(DataServiceClient)

@pytest.fixture
def mock_client(mocker):
    """Мок для DataServiceClient"""
    return mocker.AsyncMock()

@pytest.fixture
def antifraud_client(mocker):
    """Экземпляр AntifraudServiceClient без __init__ с замоканным post."""
    client = AntifraudServiceClient.__new__(AntifraudServiceClient)
    mocker.patch.object(client, 'post', mocker.AsyncMock())
    return client


@pytest.fixture
def repo(mock_client):
    """Репозиторий, использующий мок data-service клиента."""
    return DataServiceRepository(data_service_client=mock_client)


@pytest.fixture
def mock_history_scorer(mocker):
    return mocker.Mock(spec=HistoryScorer)

@pytest.fixture
def repeater_rules():
    return RepeaterRules(
        age=[
            RangePoints(min=18, max=25, points=1),
            RangePoints(min=26, max=40, points=3),
            RangePoints(min=41, max=None, points=2),
        ],
        income=[
            RangePoints(min=10_000, max=29_999, points=1),
            RangePoints(min=30_000, max=49_999, points=2),
            RangePoints(min=50_000, max=None, points=3),
        ],
        employment={
            'freelance': 1,
            'full_time': 3,
        },
        property=2,
        min_score=6,
        product_mapping=[
            ProductRule(min_score=0, product=None),
            ProductRule(min_score=7, product='LoyaltyLoan'),
            ProductRule(min_score=9, product='AdvantagePlus'),
            ProductRule(min_score=10, product='PrimeCredit'),
        ],
        history_age_points=3,
        last_loan_amount=[
            RangePoints(min=None, max=49_999, points=1),
            RangePoints(min=50_000, max=100_000, points=2),
            RangePoints(min=100_001, max=None, points=3),
        ],
    )


@pytest.fixture
def test_user():
    """Тестовый пользователь с валидными данными профиля."""
    return User(
        phone='79123456789',
        age=26,
        monthly_income=50_000,
        employment_type=EmploymentType.full_time,
        has_property=True
    )


@pytest.fixture
def test_profile():
    return Profile(
        age=35,
        monthly_income=60_000,
        employment_type=EmploymentType.freelance,
        has_property=False,
    )

@pytest.fixture
def test_product():
    """Продукт для проверки расчётов и валидаций."""
    return Product(
        name=ProductNameType.LoyaltyLoan,
        max_amount=50_000_00,
        term_days=60,
        interest_rate_daily=Decimal('1.8')
    )

@pytest.fixture
def pioneer_rules():
    return PioneerRules(
        age=[
            RangePoints(min=18, max=25, points=1),
            RangePoints(min=26, max=40, points=3),
            RangePoints(min=41, max=None, points=2),
        ],
        income=[
            RangePoints(min=10_000, max=29_999, points=1),
            RangePoints(min=30_000, max=49_999, points=2),
            RangePoints(min=50_000, max=None, points=3),
        ],
        employment={
            'freelance': 1,
            'full_time': 3,
        },
        property=2,
        min_score=4,
        product_mapping=[
            ProductRule(min_score=0, product=None),
            ProductRule(min_score=5, product=ProductNameType.MicroLoan),
            ProductRule(min_score=7, product=ProductNameType.QuickMoney),
            ProductRule(min_score=9, product=ProductNameType.ConsumerLoan),
        ],
    )


@pytest.fixture
def products_list():
    """Набор продуктов, используемый в тестах скоринга."""
    return [
        Product(
            name=ProductNameType.MicroLoan,
            max_amount=500_000,
            term_days=365,
            interest_rate_daily=Decimal('0.5')),
        Product(
            name=ProductNameType.QuickMoney,
            max_amount=1_000_000,
            term_days=180,
            interest_rate_daily=Decimal('1.0')),
        Product(
            name=ProductNameType.ConsumerLoan,
            max_amount=5_000_000,
            term_days=3650,
            interest_rate_daily=Decimal('2.0')),
        Product(
            name=ProductNameType.LoyaltyLoan,
            max_amount=500_000,
            term_days=365,
            interest_rate_daily=Decimal('0.5')),
        Product(
            name=ProductNameType.AdvantagePlus,
            max_amount=1_000_000,
            term_days=180,
            interest_rate_daily=Decimal('1.0')),
        Product(
            name=ProductNameType.PrimeCredit,
            max_amount=5_000_000,
            term_days=3650,
            interest_rate_daily=Decimal('2.0')),
    ]
