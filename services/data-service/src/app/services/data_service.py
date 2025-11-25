import logging

from common.core.tracing import get_tracer
from common.schemas.data_request import UserDataRequest
from common.schemas.loan import LoanEntry, LoanEntryUpdate
from common.schemas.profile import Profile
from opentelemetry import trace

from app.api.v1.schemas.responses import UserDataResponse
from app.data_sources.models.profile import Profile as ProfileORM
from app.data_sources.protocols.data_repository import UserRepositoryProtocol
from app.services.exceptions import DataNotFoundError, InvalidUserDataError
from app.services.profile_snapshot_service import ProfileSnapshotService

logger = logging.getLogger(__name__)
tracer = get_tracer()


class DataService:
    """Сервис для работы с данными пользователей."""

    def __init__(
        self,
        data_repository: UserRepositoryProtocol,
        snapshot_service: ProfileSnapshotService,
    ) -> None:
        self.data_repository = data_repository
        self.snapshot_service = snapshot_service

    @tracer.start_as_current_span('get_user_data_by_phone')
    async def get_user_data_by_phone(self, phone: str) -> UserDataResponse:
        """
        Возвращает профиль пользователя и историю займов.
        """

        logger.info(f'Fetching user data for phone={phone}')

        span = trace.get_current_span()
        span.set_attribute('phone', phone)

        profile_orm = await self.data_repository.get_user_by_phone(phone)
        if profile_orm is None:
            logger.warning(f'User not found: phone={phone}')
            span.set_attribute('user_found', False)
            raise DataNotFoundError(f'User with phone {phone} not found')

        history_orm = await self.data_repository.get_history_by_phone(phone)

        logger.debug(f'User data fetched: profile=True, loans={len(history_orm)}')

        profile_schema = Profile.model_validate(profile_orm, from_attributes=True)
        history_schema = [
            LoanEntry.model_validate(loan, from_attributes=True)
            for loan in history_orm
        ]

        return UserDataResponse(
            phone=phone,
            profile=profile_schema,
            history=history_schema or [],
        )

    @tracer.start_as_current_span('create_or_update_user_data')
    async def create_or_update_user_data(self, data: UserDataRequest) -> int:
        """
        Создаёт или обновляет данные пользователя.
        """

        logger.info(
            f'Processing user update: phone={data.phone}, '
            f'profile={data.profile is not None}, '
            f'loan_entry={data.loan_entry is not None}'
        )

        span = trace.get_current_span()
        span.set_attribute('phone', data.phone)
        span.set_attribute('has_profile', data.profile is not None)
        span.set_attribute('has_loan_entry', data.loan_entry is not None)

        if data.profile is None and data.loan_entry is None:
            logger.error('Invalid update request: '
                         'both profile and loan_entry are missing')
            span.set_attribute('error', 'no_profile_and_no_loan')
            raise InvalidUserDataError(
                'At least profile or loan_entry must be provided'
            )

        user = await self.data_repository.get_user_by_phone(data.phone)
        created_new_user = False

        if data.profile:
            created_new_user = await self._create_or_update_profile(
                data.phone, data.profile, user
            )
            user = await self.data_repository.get_user_by_phone(data.phone)

        if data.loan_entry:
            await self._create_or_update_loan_entry(
                data.phone, data.loan_entry, user
            )

        if created_new_user:
            logger.info(f'New user created: phone={data.phone}')
        else:
            logger.info(f'User updated: phone={data.phone}')

        return 201 if created_new_user else 200

    @tracer.start_as_current_span('_create_or_update_profile')
    async def _create_or_update_profile(
        self,
        phone: str,
        profile: Profile,
        user_orm: ProfileORM | None,
    ) -> bool:
        """
        Создаёт или обновляет профиль пользователя.
        """

        span = trace.get_current_span()

        is_new = user_orm is None
        span.set_attribute('profile_is_new', is_new)

        if is_new:
            logger.info(f'Creating new profile: phone={phone}')
            await self.data_repository.create_user(phone, profile)
            return True

        logger.info(f'Updating profile: phone={phone}')
        await self.data_repository.update_user(phone, profile)
        return False

    @tracer.start_as_current_span('_create_or_update_loan_entry')
    async def _create_or_update_loan_entry(
        self,
        phone: str,
        loan_entry: LoanEntry | LoanEntryUpdate,
        user_orm: ProfileORM | None,
    ) -> None:
        """
        Создаёт или обновляет запись займа пользователя.
        """

        span = trace.get_current_span()
        span.set_attribute('loan_id', loan_entry.loan_id)

        if user_orm is None:
            logger.error(
                f'Loan update failed: user not found for phone={phone}'
            )
            raise DataNotFoundError(
                f'User with phone {phone} not found during loan operation'
            )

        history = await self.data_repository.get_history_by_phone(phone)

        if isinstance(loan_entry, LoanEntryUpdate):
            logger.info(
                f'Updating loan entry: phone={phone}, loan_id={loan_entry.loan_id}'
            )

            existing_loan = next(
                (loan for loan in history if loan.loan_id == loan_entry.loan_id),
                None,
            )
            if not existing_loan:
                logger.warning(
                    f'Loan entry not found: phone={phone}, loan_id={loan_entry.loan_id}'
                )
                raise DataNotFoundError(
                    f'Loan entry {loan_entry.loan_id} not found for user {phone}'
                )

            await self.data_repository.update_loan_entry(phone, loan_entry)
        else:
            logger.info(
                f'Creating new loan entry: phone={phone}, loan_id={loan_entry.loan_id}'
            )
            span.set_attribute('loan_create', True)

            loan_orm = await self.data_repository.create_loan_entry(
                phone, loan_entry
            )

            if loan_orm is None:
                logger.error(
                    f'Loan creation returned None: '
                    f'phone={phone}, loan_id={loan_entry.loan_id}'
                )
                return

            logger.info(
                f'Creating snapshot for loan: '
                f'phone={phone}, loan_id={loan_entry.loan_id}'
            )
            await self.snapshot_service.create_snapshot(user_orm, loan_orm)
