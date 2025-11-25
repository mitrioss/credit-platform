from typing import cast

from common.schemas.loan import LoanEntry as LoanEntrySchema
from common.schemas.loan import LoanEntryUpdate as LoanEntryUpdateSchema
from common.schemas.profile import Profile as ProfileSchema
from sqlalchemy import select, text, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.data_sources.models.loan import LoanEntry as LoanEntryORM
from app.data_sources.models.profile import Profile as ProfileORM


class PostgresRepository:
    """Репозиторий для доступа к данным в PostgreSQL."""

    def __init__(self, session_maker: async_sessionmaker[AsyncSession]):
        self._session_maker = session_maker

    async def check_connection(self) -> None:
        """Проверяет подключение к Postgres (выбрасывает исключение при ошибке)."""

        async with self._session_maker() as session:
            await session.execute(text('SELECT 1;'))

    async def get_user_by_phone(self, phone: str) -> ProfileORM | None:
        """Возвращает ORM-профиль пользователя по номеру телефона или None."""

        async with self._session_maker() as session:
            profile_orm = await session.scalar(
                select(ProfileORM).where(ProfileORM.phone == phone)
            )

            if profile_orm is None:
                return None

            return profile_orm

    async def get_history_by_phone(self, phone: str) -> list[LoanEntryORM]:
        """Возвращает историю займов пользователя, отсортированную по дате выдачи."""

        async with self._session_maker() as session:
            result = await session.scalars(
                select(LoanEntryORM)
                .join(ProfileORM, LoanEntryORM.profile_id == ProfileORM.id)
                .where(ProfileORM.phone == phone)
                .order_by(LoanEntryORM.issue_date.desc())
            )

            loans: list[LoanEntryORM] = list(result)

            return loans

    async def create_user(self, phone: str, profile: ProfileSchema) -> None:
        """Создаёт запись профиля, если пользователь с номером ещё отсутствует."""

        async with self._session_maker.begin() as session:
            existing = await session.scalar(
                select(ProfileORM).where(ProfileORM.phone == phone)
            )

            if existing:
                return

            new_profile = ProfileORM(phone=phone, **profile.model_dump())
            session.add(new_profile)

    async def update_user(self, phone: str, profile: ProfileSchema) -> None:
        """Обновляет профиль пользователя."""

        async with self._session_maker.begin() as session:
            profile_orm = await session.scalar(
                select(ProfileORM).where(ProfileORM.phone == phone)
            )

            profile_orm = cast(ProfileORM, profile_orm)

            profile_orm.age = profile.age
            profile_orm.monthly_income = profile.monthly_income
            profile_orm.employment_type = profile.employment_type
            profile_orm.has_property = profile.has_property

    async def create_loan_entry(
            self,
            phone: str,
            loan_entry: LoanEntrySchema
        ) -> LoanEntryORM | None:
        """Добавляет новую запись о кредите, если такого loan_id ещё нет."""

        async with self._session_maker.begin() as session:
            profile = await session.scalar(
                select(ProfileORM).where(ProfileORM.phone == phone)
            )
            profile = cast(ProfileORM, profile)

            existing_loan = await session.scalar(
                select(LoanEntryORM).where(LoanEntryORM.loan_id == loan_entry.loan_id)
            )
            if existing_loan:
                return None

            new_loan_entry = LoanEntryORM(
                profile_id=profile.id,
                **loan_entry.model_dump()
            )
            session.add(new_loan_entry)
            await session.flush()

            return new_loan_entry

    async def update_loan_entry(
            self,
            phone: str,
            loan_entry: LoanEntryUpdateSchema
    ) -> None:
        """Обновляет статус и дату закрытия существующего кредита."""

        async with self._session_maker.begin() as session:
            profile = await session.scalar(
                select(ProfileORM).where(ProfileORM.phone == phone)
            )

            profile = cast(ProfileORM, profile)

            await session.execute(
                update(LoanEntryORM)
                .where(
                    LoanEntryORM.loan_id == loan_entry.loan_id,
                    LoanEntryORM.profile_id == profile.id,
                )
                .values(
                    status=loan_entry.status,
                    close_date=loan_entry.close_date,
                )
            )
