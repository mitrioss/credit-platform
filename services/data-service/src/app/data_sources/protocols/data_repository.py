from typing import Protocol

from common.schemas.loan import LoanEntry, LoanEntryUpdate
from common.schemas.profile import Profile

from app.data_sources.models.loan import LoanEntry as LoanEntryORM
from app.data_sources.models.profile import Profile as ProfileORM


class UserRepositoryProtocol(Protocol):
    """Описывает операции для чтения и изменения профиля и кредитной истории."""

    async def check_connection(self) -> None:
        """Проверяет подключение к Postgres."""
        ...

    async def get_user_by_phone(self, phone: str) -> ProfileORM | None: ...
    """Возвращает ORM-профиль или None."""

    async def get_history_by_phone(self, phone: str) -> list[LoanEntryORM]: ...
    """Возвращает список ORM-займов пользователя."""

    async def create_user(self, phone: str, profile: Profile) -> None: ...
    """Создаёт нового пользователя."""

    async def create_loan_entry(
        self,
        phone: str,
        loan_entry: LoanEntry,
    ) -> LoanEntryORM | None: ...
    """Создаёт LoanEntry. Возвращает ORM или None, если займ уже есть."""

    async def update_user(self, phone: str, profile: Profile) -> None: ...
    """Обновляет профиль пользователя."""

    async def update_loan_entry(
        self,
        phone: str,
        loan_entry: LoanEntryUpdate,
    ) -> None: ...
    """Обновляет существующий займ."""
