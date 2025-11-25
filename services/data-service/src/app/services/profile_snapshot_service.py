

from app.api.v1.schemas.responses import ProfileSnapshot
from app.data_sources.models.loan import LoanEntry as LoanEntryORM
from app.data_sources.models.profile import Profile as ProfileORM
from app.data_sources.protocols.profile_snapshot_repository import (
    SnapshotProfileRepositoryProtocol,
)
from app.services.exceptions import DataNotFoundError


class ProfileSnapshotService:
    """Сервис для работы со snapshot'ами профиля."""

    def __init__(self, snapshot_repo: SnapshotProfileRepositoryProtocol):
        self._repo = snapshot_repo

    async def get_snapshot_by_loan_id(self, loan_id: str) -> ProfileSnapshot:
        """
        Возвращает snapshot профиля по ID займа.
        Поднимает исключение, если snapshot не найден.
        """

        snapshot = await self._repo.get_snapshot_by_loan_id(loan_id)

        if snapshot is None:
            raise DataNotFoundError(
                f'Snapshot for loan_id={loan_id} not found'
            )

        return ProfileSnapshot.model_validate(snapshot, from_attributes=True)

    async def create_snapshot(
        self,
        profile: ProfileORM,
        loan_entry: LoanEntryORM,
    ) -> None:
        """
        Создаёт snapshot для займа, если он ещё не существует.
        """

        await self._repo.create_snapshot(profile, loan_entry)
