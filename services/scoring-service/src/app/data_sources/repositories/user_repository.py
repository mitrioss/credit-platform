from datetime import UTC, datetime
from decimal import Decimal

from common.schemas.product import Product
from common.types.enums import EmploymentType, ProductNameType

from app.api.v1.schemas.user import User
from app.domain.loan_record import LoanRecord


class UserRepository:
    def __init__(self) -> None:
        self.data_user: dict[int, User] = {}
        self.user_loan_history: dict[int, list[LoanRecord]] = {}
        self.next_id: int = 1

    def get_user_by_id(self, id: int) -> User | None:
        return self.data_user.get(id)

    def get_user_by_phone(self, phone: str) -> User | None:
        for user in self.data_user.values():
            if user.phone == phone:
                return user
        return None

    def get_user_loan_records_by_user_id(self, user_id: int) -> list[LoanRecord]:
        return self.user_loan_history.get(user_id, [])

    def get_user_loan_records_by_phone(self, phone: str) -> list[LoanRecord]:
        for id, user in self.data_user.items():
            if phone == user.phone:
                return self.user_loan_history.get(id, [])
        return []

    def add_user(self, user: User) -> int:
        user_id = self.next_id
        self.data_user[user_id] = user
        self.user_loan_history[user_id] = []
        self.next_id += 1

        return user_id

    def add_loan_record(self, user: User, product: Product) -> None:
        user_id = None
        for u_id, u in self.data_user.items():
            if u == user:
                user_id = u_id

        if user_id is None:
            raise ValueError(f'Пользователь с id={user_id} не найден')
        today = datetime.now(UTC).date()


        loan_record = LoanRecord(
            product_name=product.name,
            amount=product.max_amount,
            issue_date=today,
            term_days=product.term_days,
            status='open',
            close_date=None
        )

        self.user_loan_history[user_id].append(loan_record)

def populate_repository(repo: UserRepository) -> None:
    """
    Создаёт репозиторий с тремя примерами пользователей и их займами.
    """
    user1 = User(
        phone='79990000001',
        age=28,
        monthly_income=120_000_00,
        employment_type=EmploymentType.full_time,
        has_property=True,
    )
    repo.add_user(user1)

    product1 = Product(
        name=ProductNameType.ConsumerLoan,
        max_amount=50_000_00,
        term_days=30,
        interest_rate_daily=Decimal(25),
    )
    repo.add_loan_record(user1, product1)

    user2 = User(
        phone='79990000002',
        age=35,
        monthly_income=85_000_00,
        employment_type=EmploymentType.freelance,
        has_property=False,
    )
    repo.add_user(user2)

    product2 = Product(
        name=ProductNameType.QuickMoney,
        max_amount=10_000_00,
        term_days=60,
        interest_rate_daily=Decimal(50),
    )
    product3 = Product(
        name=ProductNameType.PrimeCredit,
        max_amount=300_000_00,
        term_days=140,
        interest_rate_daily=Decimal(5),
    )
    repo.add_loan_record(user2, product2)
    repo.add_loan_record(user2, product3)

    user3 = User(
        phone='79990000003',
        age=42,
        monthly_income=11_000_00,
        employment_type=EmploymentType.jobless,
        has_property=True,
    )
    repo.add_user(user3)

    product4 = Product(
        name=ProductNameType.LoyaltyLoan,
        max_amount=500_000_00,
        term_days=180,
        interest_rate_daily=Decimal(15),
    )
    repo.add_loan_record(user3, product4)
