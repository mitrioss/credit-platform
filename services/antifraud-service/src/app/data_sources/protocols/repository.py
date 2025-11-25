from typing import Protocol

from app.domain.loan import LoanEntry
from app.domain.profile_snapshot import ProfileSnapshot


class RepositoryProtocol(Protocol):
    """Протокол для взаимодействия с БД."""

    async def get_history_by_phone(self, phone: str) -> list[LoanEntry] | None:
        """Возвращает историю займов по номеру телефона клиента.
        Args:
            phone (str): Номер телефона клиента.
        Returns:
            List[LoanEntry] | None: Список записей истории займов или None,
            если клиент не найден.
        """
        ...

    async def get_snapshot_by_loan_id(self, loan_id: str) -> ProfileSnapshot | None:
        """Возвращает снимок профиля по идентификатору займа.
        Args:
            loan_id (int): Идентификатор займа.
        Returns:
            ProfileSnapshot: Снимок профиля.
        """
        ...
