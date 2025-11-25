from datetime import UTC, date, datetime
from decimal import Decimal
from typing import cast

from common.schemas.loan import LoanEntry
from common.schemas.profile import Profile
from common.types.enums import EmploymentType, FlowType, ProductNameType, StatusType
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.data_sources.models.product import Product as ProductORM
from app.data_sources.models.profile import Profile as ProfileORM
from app.data_sources.protocols.data_repository import UserRepositoryProtocol
from app.services.profile_snapshot_service import ProfileSnapshotService


async def populate_products(session_maker: async_sessionmaker[AsyncSession]) -> None:
    """Заполняет таблицу продуктов начальными данными, если она ещё пуста."""
    async with session_maker() as session:
        existing = await session.execute(select(ProductORM))
        if existing.scalars().first() is not None:
            return

        products = [
            ProductORM(
                flow_type=FlowType.pioneer,
                name=ProductNameType.ConsumerLoan,
                max_amount=500_000,
                term_days=365,
                interest_rate_daily=Decimal('1.5'),
            ),
            ProductORM(
                flow_type=FlowType.pioneer,
                name=ProductNameType.QuickMoney,
                max_amount=200_000,
                term_days=180,
                interest_rate_daily=Decimal('2.0'),
            ),
            ProductORM(
                flow_type=FlowType.pioneer,
                name=ProductNameType.MicroLoan,
                max_amount=100_000,
                term_days=90,
                interest_rate_daily=Decimal('4.3'),
            ),
            ProductORM(
                flow_type=FlowType.repeater,
                name=ProductNameType.PrimeCredit,
                max_amount=500_000,
                term_days=365,
                interest_rate_daily=Decimal('1.5'),
            ),
            ProductORM(
                flow_type=FlowType.repeater,
                name=ProductNameType.AdvantagePlus,
                max_amount=200_000,
                term_days=180,
                interest_rate_daily=Decimal('2.0'),
            ),
            ProductORM(
                flow_type=FlowType.repeater,
                name=ProductNameType.LoyaltyLoan,
                max_amount=100_000,
                term_days=90,
                interest_rate_daily=Decimal('4.3'),
            ),
        ]
        session.add_all(products)
        await session.commit()


async def populate_repository(
        user_repository: UserRepositoryProtocol,
        snapshot_service: ProfileSnapshotService
    ) -> None:
    """Заполняет репозиторий тестовыми пользователями и кредитными записями."""

    profile_1 = Profile(
        age=26,
        monthly_income=50000,
        employment_type=EmploymentType.full_time,
        has_property=False,
    )

    profile_2 = Profile(
        age=18,
        monthly_income=10000,
        employment_type=EmploymentType.freelance,
        has_property=False,
    )

    profile_3 = Profile(
        age=17,
        monthly_income=9999,
        employment_type=EmploymentType.unemployed,
        has_property=True,
    )

    profile_4 = Profile(
        age=27,
        monthly_income=70000,
        employment_type=EmploymentType.freelance,
        has_property=True,
    )

    await user_repository.create_user('79990000001', profile_1)
    await user_repository.create_user('79990000002', profile_2)
    await user_repository.create_user('79990000003', profile_3)
    await user_repository.create_user('79990000004', profile_4)

    loan_1 = LoanEntry(
        loan_id=generate_loan_id('79990000001'),
        product_name=ProductNameType.MicroLoan,
        amount=1000000,
        issue_date=date(2025, 11, 15),
        term_days=300,
        interest_rate_daily=Decimal('10.5'),
        overdue=False,
        status=StatusType.open,
        close_date=None,
    )

    loan_2 = LoanEntry(
        loan_id=generate_loan_id('79990000001'),
        product_name=ProductNameType.PrimeCredit,
        amount=5000000,
        issue_date=date(2025, 2, 15),
        term_days=90,
        interest_rate_daily=Decimal('10.5'),
        overdue=False,
        status=StatusType.closed,
        close_date=date(2025, 3, 15),
    )

    await user_repository.create_loan_entry('79990000001', loan_1)
    await user_repository.create_loan_entry('79990000001', loan_2)


    loan_1 = LoanEntry(
        loan_id=generate_loan_id('79990000002'),
        product_name=ProductNameType.PrimeCredit,
        amount=20_000,
        issue_date=date(2025, 10, 15),
        term_days=90,
        interest_rate_daily=Decimal('10.5'),
        overdue=False,
        status=StatusType.closed,
        close_date=date(2025, 11, 15),
    )

    await user_repository.create_loan_entry('79990000002', loan_1)

    loan_1 = LoanEntry(
        loan_id=generate_loan_id('79990000003'),
        product_name=ProductNameType.PrimeCredit,
        amount=20_000,
        issue_date=date(2025, 10, 15),
        term_days=90,
        interest_rate_daily=Decimal('10.5'),
        overdue=False,
        status=StatusType.closed,
        close_date=date(2025, 11, 15),
    )


    await user_repository.create_loan_entry('79990000003', loan_1)

    loan_1 = LoanEntry(
        loan_id=generate_loan_id('79990000004'),
        product_name=ProductNameType.LoyaltyLoan,
        amount=30_000,
        issue_date=date(2025, 11, 15),
        term_days=5,
        interest_rate_daily=Decimal('55.5'),
        overdue=True,
        status=StatusType.closed,
        close_date=date(2025, 11, 21),
    )

    loan_2 = LoanEntry(
        loan_id='222',
        product_name=ProductNameType.PrimeCredit,
        amount=50_000,
        issue_date=date(2025, 1, 15),
        term_days=90,
        interest_rate_daily=Decimal('10.5'),
        overdue=False,
        status=StatusType.open,
        close_date=None,
    )

    await user_repository.create_loan_entry('79990000004', loan_1)

    # достаём ORM профиль
    profile_orm = await user_repository.get_user_by_phone('79990000004')
    profile_orm = cast(ProfileORM, profile_orm)

    # достаём ORM loan_1 (который уже в базе)
    history = await user_repository.get_history_by_phone('79990000004')
    loan_1_orm = next(loan for loan in history if loan.loan_id == loan_1.loan_id)

    await user_repository.create_loan_entry('79990000004', loan_2)
    await snapshot_service._repo.create_snapshot(
        profile=ProfileORM(
            id=profile_orm.id,
            phone=profile_orm.phone,
            age=27,
            monthly_income=30000,
            employment_type=EmploymentType.freelance,
            has_property=True,
        ),
        loan_entry=loan_1_orm,
    )

    for phone in ['79990000001', '79990000002', '79990000003']:
        profile_orm = await user_repository.get_user_by_phone(phone)
        profile_orm = cast(ProfileORM, profile_orm)

        history = await user_repository.get_history_by_phone(phone)
        if not history:
            continue

        loan_orm = history[0]

        await snapshot_service._repo.create_snapshot(
            profile=ProfileORM(
                id=profile_orm.id,
                phone=profile_orm.phone,
                age=profile_orm.age,
                monthly_income=profile_orm.monthly_income,
                employment_type=profile_orm.employment_type,
                has_property=profile_orm.has_property,
            ),
            loan_entry=loan_orm,
        )

def generate_loan_id(phone: str) -> str:
    """Создаёт уникальный идентификатор займа формата loan_{phone}_{timestamp}."""
    timestamp = datetime.now(UTC).strftime('%Y%m%d%H%M%S')
    return f'loan_{phone}_{timestamp}'
