from app.api.v1.schemas.loan_entry import LoanEntry, LoanEntryUpdate
from app.api.v1.schemas.profile import Profile
from app.api.v1.schemas.user_data import UserDataRequest, UserDataResponse
from app.data_sources.protocols.data_repository_protocol import UserRepositoryProtocol
from app.services.exceptions import DataConflictError, DataNotFoundError


class DataService:
    """Сервис для работы с данными пользователей.

    Args:
    data_repository (UserRepositoryProtocol): Репозиторий для доступа к
        данным пользователей.
    Raises:
        DataNotFoundError: Если запрошенный профиль или запись не найдены.
        DataConflictError: Если возникает конфликт данных при создании записи.
    Returns:
        UserDataResponse: Ответ с данными пользователя.
    """

    def __init__(self, data_repository: UserRepositoryProtocol):
        self.data_repository = data_repository

    async def get_user_data_by_phone(self, phone: str) -> UserDataResponse:
        """Возвращает данные пользователя и историю займов по номеру телефона.

        Args:
            phone: Номер телефона пользователя.

        Raises:
            DataNotFoundError: Если пользователь не найден.

        Returns:
            UserDataResponse: Профиль и история займов пользователя.
        """
        profile = await self.data_repository.get_user_by_phone(phone)
        if not profile:
            raise DataNotFoundError(f'Пользователь с номером {phone} не найден')
        history = await self.data_repository.get_history_by_phone(phone) or []

        return UserDataResponse(phone=phone, profile=profile, history=history)

    async def create_or_update_user_data(self, data: UserDataRequest) -> int:
        """Создаёт или обновляет данные пользователя.

        Если профиль не существует — создаётся новый.
        Если запись о кредите с таким loan_id уже есть — вызывает DataConflictError.

        Args:
            data: Данные пользователя.

        Raises:
            DataNotFoundError: Пользователь не найден при обновлении данных.
            DataConflictError: Конфликт при создании записи.
        Returns:
            int: HTTP статус код (201 — создан, 200 — обновлён).
        """
        if data.profile is None and data.loan_entry is None:
            raise DataNotFoundError('Нужно передать хотя бы profile или loan_entry')

        user = await self.data_repository.get_user_by_phone(data.phone)
        created_new_user = False

        if data.profile:
            created_new_user = await self._create_or_update_profile(
                data.phone, data.profile, user
            )

        if data.loan_entry:
            await self._create_or_update_loan_entry(
                data.phone, data.loan_entry, user, created_new_user
            )

        return 201 if created_new_user else 200

    async def _create_or_update_profile(
        self, phone: str, profile: Profile, user: Profile | None
    ) -> bool:
        """Создаёт или обновляет профиль пользователя.

        Returns:
            bool: True, если создан новый профиль, False — если обновлён существующий.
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
        created_new_user: bool,
    ) -> None:
        """Создаёт или обновляет запись о кредите пользователя.
        Raises:
            DataNotFoundError: Если пользователь не найден при обновлении.
        """
        if not user and not created_new_user:
            raise DataNotFoundError(f'Пользователь с номером {phone} не найден')

        if isinstance(loan_entry, LoanEntryUpdate):
            await self._update_loan_entry(phone, loan_entry)
        else:
            await self._create_loan_entry(phone, loan_entry)

    async def _create_loan_entry(self, phone: str, loan_entry: LoanEntry) -> None:
        """Создаёт новую запись о кредите.

        Raises:
            DataConflictError: Если запись с таким loan_id уже существует.
        """
        try:
            await self.data_repository.create_loan_entry(phone, loan_entry)
        except DataConflictError as e:
            raise DataConflictError(str(e)) from e

    async def _update_loan_entry(
        self, phone: str, loan_entry_update: LoanEntryUpdate
    ) -> None:
        """Обновляет существующую запись о кредите.

        Raises:
            DataNotFoundError: Если запись с указанным loan_id не найдена.
        """
        history = await self.data_repository.get_history_by_phone(phone)
        for existing_entry in history:
            if existing_entry.loan_id == loan_entry_update.loan_id:
                try:
                    await self.data_repository.update_loan_entry(
                        phone, loan_entry_update
                    )
                except ValueError as e:
                    raise DataNotFoundError(
                        f'Запись с loan_id {loan_entry_update.loan_id} не найдена'
                        f' для пользователя с номером телефона {phone}'
                    ) from e
                break
        else:
            raise DataNotFoundError(
                f'Запись с loan_id {loan_entry_update.loan_id} не найдена'
                f' для пользователя с номером телефона {phone}'
            )
