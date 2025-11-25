from typing import Protocol

from app.data_sources.models.loan import LoanEntry as LoanEntryORM
from app.data_sources.models.profile import Profile as ProfileORM
from app.data_sources.models.profile_snapshot import ProfileSnapshot as SnapshotORM


class SnapshotProfileRepositoryProtocol(Protocol):
    async def get_snapshot_by_loan_id(self, loan_id: str) -> SnapshotORM | None:
        """Возвращает снимок профиля, связанный с указанным займом."""
        ...


    async def create_snapshot(
            self,
            profile: ProfileORM,
            loan_entry: LoanEntryORM,
    ) -> None:
        """Создаёт снимок профиля на момент выдачи займа."""
        ...
