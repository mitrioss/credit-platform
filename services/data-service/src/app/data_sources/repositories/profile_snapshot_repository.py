from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.data_sources.models.loan import LoanEntry as LoanEntryORM
from app.data_sources.models.profile import Profile as ProfileORM
from app.data_sources.models.profile_snapshot import ProfileSnapshot as SnapshotORM


class ProfileSnapshotRepository:

    def __init__(self, session_maker: async_sessionmaker[AsyncSession]):
        self._session_maker = session_maker

    async def get_snapshot_by_loan_id(self, loan_id: str) -> SnapshotORM | None:
        async with self._session_maker() as session:
            result = await session.scalar(
                select(SnapshotORM).where(SnapshotORM.loan_id == loan_id)
            )

            if result is None:
                return None

            return result

    async def create_snapshot(
            self,
            profile: ProfileORM,
            loan_entry: LoanEntryORM
    ) -> None:
        async with self._session_maker.begin() as session:
            exists = await session.scalar(
                select(SnapshotORM).where(
                    SnapshotORM.loan_id == loan_entry.loan_id
                )
            )
            if exists:
                return

            snapshot = SnapshotORM(
                profile_id=profile.id,
                loan_id=loan_entry.loan_id,
                age=profile.age,
                monthly_income=profile.monthly_income,
                employment_type=profile.employment_type,
                has_property=profile.has_property,
                snapshot_date=datetime.now(UTC).date(),
            )
            session.add(snapshot)
