from typing import Protocol

from common.schemas.product import Product
from common.schemas.user import User

from app.domain.loan_record import LoanRecord


class DataRepositoryProtocol(Protocol):
    async def get_user_data(
            self,
            phone: str
    ) -> tuple[User, list[LoanRecord]] | None: ...

    async def add_user(self, user: User) -> None: ...

    async def add_loan_record(self, user: User, product: Product) -> None: ...
