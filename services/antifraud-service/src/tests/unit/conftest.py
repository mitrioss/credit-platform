from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from common.schemas.profile import Profile
from common.schemas.user import User
from common.types.enums import EmploymentType, ProductNameType, StatusType

from app.config.rules_config import EmploymentDowngrade, PioneerRules, RepeaterRules
from app.data_sources.repositories.data_service_repository import DataServiceRepository
from app.domain.loan import LoanEntry
from app.domain.profile_snapshot import ProfileSnapshot
from app.external.clients.data_service_client import DataServiceClient
from app.external.redis.client import RedisClient
from app.services.antifraud_service import AntifraudService
from app.services.attempts_service import AttemptsService
from app.services.checkers.pioneer import PioneerChecker
from app.services.checkers.repeater import RepeaterChecker


@pytest.fixture
def cache_mock(mocker):
    return mocker.AsyncMock()


@pytest.fixture
def attempts(cache_mock):
    return AttemptsService(cache=cache_mock)


@pytest.fixture
def mock_client(mocker):
    return mocker.AsyncMock(spec=DataServiceClient)


@pytest.fixture
def repository(mock_client):
    return DataServiceRepository(data_service_client=mock_client)


@pytest.fixture
def data_service_client(mocker):
    """Экземпляр DataServiceClient без вызова __init__ и с замоканным get."""
    client = DataServiceClient.__new__(DataServiceClient)
    mocker.patch.object(client, 'get', mocker.AsyncMock())
    return client

@pytest.fixture
def mock_redis_client(mocker):
    """Асинхронный мок redis клиента."""
    return mocker.AsyncMock()

@pytest.fixture
def redis_client():
    """RedisClient с тестовыми параметрами."""
    return RedisClient(host='localhost', port=6379, ttl=60, prefix='af')

@pytest.fixture
def pioneer_rules():
    return PioneerRules(
        min_age=18,
        min_monthly_income=10_000,
        disallowed_employment_types=[EmploymentType.unemployed],
        attempts_window_hours=24,
        max_attempts_window_hours=3,
        min_income_with_property=30_000,
    )

@pytest.fixture
def attempts_service(mocker):
    return mocker.AsyncMock(spec=AttemptsService)

@pytest.fixture
def pioneer_checker(pioneer_rules, attempts_service):
    return PioneerChecker(
        pioneer_rules=pioneer_rules, attempts_service=attempts_service
    )


@pytest.fixture
def repeater_rules():
    return RepeaterRules(
        min_age=18,
        min_monthly_income=10_000,
        disallowed_employment_types=[EmploymentType.unemployed],
        open_status_max_days=180,
        income_increase_threshold=Decimal('2.0'),
        income_decrease_threshold=Decimal('0.5'),
        allowed_profile_change_days=30,
        employment_downgrade=EmploymentDowngrade.model_validate(
            {
                'from': EmploymentType.full_time,
                'to': [EmploymentType.unemployed, EmploymentType.freelance],
            }
        ),
    )


@pytest.fixture
def repeater_checker(repeater_rules):
    return RepeaterChecker(repeater_rules=repeater_rules)


@pytest.fixture
def mock_attempts_service(mocker):
    service = mocker.AsyncMock()
    service.increment_attempt = mocker.AsyncMock()
    service.get_attempts_count = mocker.AsyncMock()
    return service


@pytest.fixture
def mock_repository(mocker):
    repo = mocker.AsyncMock()
    repo.get_history_by_phone = mocker.AsyncMock()
    repo.get_snapshot_by_loan_id = mocker.AsyncMock()
    return repo


@pytest.fixture
def mock_pioneer_checker(mocker):
    checker = mocker.AsyncMock()
    checker.check = mocker.AsyncMock(return_value=[])
    return checker


@pytest.fixture
def mock_repeater_checker(mocker):
    checker = mocker.AsyncMock()
    checker.check = mocker.AsyncMock(return_value=[])
    return checker


@pytest.fixture
def antifraud_service(
    mock_attempts_service, mock_repository, mock_pioneer_checker, mock_repeater_checker
):
    return AntifraudService(
        attempt_service=mock_attempts_service,
        repository=mock_repository,
        pioneer_checker=mock_pioneer_checker,
        repeater_checker=mock_repeater_checker,
    )


@pytest.fixture
def user_passed():
    return User(
        phone='79990000001',
        age=25,
        monthly_income=50_000,
        employment_type=EmploymentType.full_time,
        has_property=False,
    )


@pytest.fixture
def user_rejected():
    return User(
        phone='79990000002',
        age=19,
        monthly_income=9_000,
        employment_type=EmploymentType.unemployed,
        has_property=False,
    )

@pytest.fixture
def profile():
    return Profile(
        age=30,
        monthly_income=100_000,
        employment_type=EmploymentType.full_time,
        has_property=False,
    )


@pytest.fixture
def history():
    """Базовый LoanEntry для тестов RepeaterChecker."""
    return [
        LoanEntry(
            loan_id='loan-1',
            product_name=ProductNameType.MicroLoan,
            amount=100_000,
            issue_date=datetime.now(UTC).date(),
            term_days=30,
            interest_rate_daily=Decimal('0.5'),
            overdue=False,
            status=StatusType.open,
            close_date=None,
        )
    ]


@pytest.fixture
def history_with_overdue():
    """Базовый LoanEntry для тестов RepeaterChecker."""
    return [
        LoanEntry(
            loan_id='loan-1',
            product_name=ProductNameType.MicroLoan,
            amount=100_000,
            issue_date=datetime.now(UTC).date(),
            term_days=30,
            interest_rate_daily=Decimal('0.5'),
            overdue=True,
            status=StatusType.open,
            close_date=None,
        )
    ]


@pytest.fixture
def history_with_open_long():
    """Базовый LoanEntry для тестов RepeaterChecker."""
    return [
        LoanEntry(
            loan_id='loan-1',
            product_name=ProductNameType.MicroLoan,
            amount=100_000,
            issue_date=datetime.now(UTC).date() - timedelta(days=181),
            term_days=30,
            interest_rate_daily=Decimal('0.5'),
            overdue=False,
            status=StatusType.open,
            close_date=None,
        )
    ]


@pytest.fixture
def snapshot():
    """Базовый ProfileSnapshot для тестов RepeaterChecker."""
    return ProfileSnapshot(
        id=1,
        profile_id=1,
        loan_id='loan-1',
        age=30,
        monthly_income=100_000,
        employment_type=EmploymentType.full_time,
        has_property=True,
        snapshot_date=datetime.now(UTC).date(),
    )

@pytest.fixture
def snapshot_common():
    """Базовый ProfileSnapshot для тестов RepeaterChecker."""
    return ProfileSnapshot(
        id=1,
        profile_id=1,
        loan_id='loan-1',
        age=30,
        monthly_income=10_000,
        employment_type=EmploymentType.full_time,
        has_property=True,
        snapshot_date=datetime.now(UTC).date(),
    )
