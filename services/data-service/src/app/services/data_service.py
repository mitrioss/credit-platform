from common.schemas.loan import LoanEntry, LoanEntryUpdate
from common.schemas.profile import Profile
from common.schemas.user_data_request import UserDataRequest

from app.api.v1.schemas.user_data import UserDataResponse
from app.data_sources.protocols.data_repository_protocol import UserRepositoryProtocol
from app.services.exceptions import DataNotFoundError, InvalidUserDataError


class DataService:
    """Сервис для работы с данными пользователей.

    Args:
        data_repository (UserRepositoryProtocol): Репозиторий для доступа к данным.
    """

    def __init__(self, data_repository: UserRepositoryProtocol):
        self.data_repository = data_repository

    async def get_user_data_by_phone(self, phone: str) -> UserDataResponse:
        """Возвращает профиль и историю займов пользователя."""
        profile = await self.data_repository.get_user_by_phone(phone)
        if profile is None:
            raise DataNotFoundError(f'Пользователь с номером {phone} не найден')

        history = await self.data_repository.get_history_by_phone(phone)
        return UserDataResponse(phone=phone, profile=profile, history=history or [])

    async def create_or_update_user_data(self, data: UserDataRequest) -> int:
        """Создаёт или обновляет данные пользователя.

        Возвращает:
            int: 201 — создан новый пользователь, 200 — обновлён существующий.
        """
        if data.profile is None and data.loan_entry is None:
            raise InvalidUserDataError('Нужно передать хотя бы profile или loan_entry')

        user = await self.data_repository.get_user_by_phone(data.phone)
        created_new_user = False

        if data.profile:
            created_new_user = await self._create_or_update_profile(
                data.phone,
                data.profile,
                user
            )
            user = await self.data_repository.get_user_by_phone(data.phone)

        if data.loan_entry:
            await self._create_or_update_loan_entry(
                data.phone, data.loan_entry, user
            )

        return 201 if created_new_user else 200

    async def _create_or_update_profile(
        self,
        phone: str,
        profile: Profile,
        user: Profile | None,
    ) -> bool:
        """Создаёт или обновляет профиль пользователя.

        Returns:
            bool: True — создан новый профиль, False — обновлён существующий.
        """
        if not user:
            await self.data_repository.create_user(phone, profile)
            return True
        await self.data_repository.update_user(phone, profile)
        return False

    async def _create_or_update_loan_entry(
        self,
        phone: str,
        loan_entry: LoanEntry | LoanEntryUpdate,
        user: Profile | None,
    ) -> None:
        """Создаёт или обновляет запись о кредите пользователя."""
        if user is None:
            raise DataNotFoundError(
                f'Пользователь с номером {phone} не найден при операции с займом'
            )
        history = await self.data_repository.get_history_by_phone(phone)

        if isinstance(loan_entry, LoanEntryUpdate):
            existing_loan = next(
                (loan for loan in history if loan.loan_id == loan_entry.loan_id),
                None
            )
            if not existing_loan:
                raise DataNotFoundError(
                    f'Запись с loan_id {loan_entry.loan_id} не найдена '
                    f'для пользователя с номером телефона {phone}'
                )

            await self.data_repository.update_loan_entry(phone, loan_entry)
        else:
            await self.data_repository.create_loan_entry(phone, loan_entry)
