from datetime import UTC, date, datetime
from decimal import Decimal

from common.schemas.loan import LoanEntry
from common.schemas.profile import Profile
from common.types.enums import EmploymentType, ProductNameType, StatusType

from app.data_sources.protocols.data_repository_protocol import UserRepositoryProtocol


async def populate_repository(user_repository: UserRepositoryProtocol) -> None:
    """Заполняет репозиторий тестовыми пользователями и кредитными записями.

    Создает трех пользователей с различными кредитами
    """
    profile_1 = Profile(
        age=25,
        monthly_income=50000,
        employment_type=EmploymentType.full_time,
        has_property=False)
    await user_repository.create_user('79990000001', profile_1)

    loan_1 = LoanEntry(
        loan_id=generate_loan_id('79990000001'),
        product_name=ProductNameType.MicroLoan,
        amount=1000000,
        issue_date=date(2025, 1, 1),
        term_days=30,
        interest_rate_daily = Decimal('10.5'),
        status=StatusType.open,
        close_date=None,
    )
    loan_2 = LoanEntry(
        loan_id=generate_loan_id('79990000001'),
        product_name=ProductNameType.PrimeCredit,
        amount=5000000,
        issue_date=date(2025, 2, 15),
        term_days=90,
        interest_rate_daily = Decimal('10.5'),
        status=StatusType.closed,
        close_date=date(2025, 5, 15),
    )
    await user_repository.create_loan_entry('79990000001', loan_1)
    await user_repository.create_loan_entry('79990000001', loan_2)

    profile_2 = Profile(
        age=30,
        monthly_income=150000,
        employment_type=EmploymentType.jobless,
        has_property=True)
    await user_repository.create_user('79990000002', profile_2)

    loan_2 = LoanEntry(
        loan_id=generate_loan_id('79990000002'),
        product_name=ProductNameType.PrimeCredit,
        amount=5000000,
        issue_date=date(2025, 2, 15),
        term_days=90,
        interest_rate_daily = Decimal('10.5'),
        status=StatusType.closed,
        close_date=date(2025, 5, 15),
    )
    await user_repository.create_loan_entry('79990000002', loan_2)

    profile_3 = Profile(
        age=40,
        monthly_income=200000,
        employment_type=EmploymentType.freelance,
        has_property=True)
    await user_repository.create_user('79990000003', profile_3)

def generate_loan_id(phone: str) -> str:
        """Создаёт уникальный loan_id в формате loan_{phone}_{timestamp}."""
        timestamp = datetime.now(UTC).strftime('%Y%m%d%H%M%S')
        return f'loan_{phone}_{timestamp}'
