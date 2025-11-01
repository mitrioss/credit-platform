from typing import Protocol

from common.schemas.loan import LoanEntry, LoanEntryUpdate
from common.schemas.profile import Profile


class UserRepositoryProtocol(Protocol):
    """Описывает операции для чтения и изменения профиля и кредитной истории."""
    async def get_user_by_phone(self, phone: str) -> Profile | None: ...

    async def get_history_by_phone(self, phone: str) -> list[LoanEntry]: ...

    async def create_user(self, phone: str, profile: Profile) -> None: ...

    async def create_loan_entry(self, phone: str, loan_entry: LoanEntry) -> None: ...

    async def update_user(self, phone: str, profile: Profile) -> None: ...

    async def update_loan_entry(
        self,
        phone: str,
        loan_entry: LoanEntryUpdate,
    ) -> None: ...
