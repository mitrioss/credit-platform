from typing import Protocol

from common.schemas.product import Product

from app.api.v1.schemas.user import User
from app.domain.loan_record import LoanRecord


class UserRepositoryProtocol(Protocol):
    def get_user_by_id(self, id:int) -> User | None: ...

    def get_user_by_phone(self, phone:str) -> User | None: ...

    def get_user_loan_records_by_phone(self, phone: str) -> list[LoanRecord]: ...

    def get_user_loan_records_by_user_id(self, user_id: int) -> list[LoanRecord]: ...

    def add_user(self, user: User) -> int: ...

    def add_loan_record(self, user: User, product: Product) -> None: ...
