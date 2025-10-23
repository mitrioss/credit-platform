from datetime import date
from decimal import Decimal

from common.schemas.loan import LoanEntry, LoanEntryUpdate
from common.schemas.profile import Profile
from common.types.enums import EmploymentType, ProductNameType, StatusType

from app.services.exceptions import DataConflictError, DataNotFoundError


class DataRepository:
    """in-memory репозиторий для хранения профилей пользователей и истории кредитов.

    Реализует интерфейс UserRepositoryProtocol для хранения и управления
    данными пользователей и их кредитной истории в памяти. Используется
    как временное хранилище для тестирования и разработки.

    Attributes:
        data_user (dict[int, tuple[str, Profile]]): Словарь для хранения профилей,
            где ключ - уникальный id пользователя, значение - кортеж (телефон, профиль).
        history (dict[int, list[LoanEntry]]): Словарь для хранения истории займов,
            где ключ - id пользователя, значение - список записей о займах.
        next_id (int): Счетчик для генерации следующего id пользователя.
    """

    def __init__(self) -> None:
        """
        Инициализирует пустые структуры данных для хранения пользователей
        и их истории займов.
        """
        self.data_user: dict[int, tuple[str, Profile]] = {}
        self.history: dict[int, list[LoanEntry]] = {}
        self.next_id: int = 1

    async def _find_user_id_by_phone(self, phone: str) -> int | None:
        """Возвращает user_id по номеру телефона."""
        for user_id, (existing_phone, _) in self.data_user.items():
            if existing_phone == phone:
                return user_id
        return None

    async def get_user_by_phone(self, phone: str) -> Profile | None:
        """Возвращает профиль пользователя по номеру телефона."""
        user_id = await self._find_user_id_by_phone(phone)
        if user_id is not None:
            return self.data_user[user_id][1]
        return None

    async def get_history_by_phone(self, phone: str) -> list[LoanEntry]:
        """Возвращает историю займов пользователя по номеру телефона."""
        user_id = await self._find_user_id_by_phone(phone)
        if user_id is not None:
            return self.history.get(user_id, [])
        return []

    async def create_user(self, phone: str, profile: Profile) -> None:
        """Создаёт нового пользователя.

        Выбрасывает исключение DataConflictError, если пользователь с таким номером
        телефона уже существует.
        """
        if await self._find_user_id_by_phone(phone) is not None:
            raise DataConflictError(
                f'Пользователь с номером телефона {phone} уже существует'
            )

        user_id = self.next_id
        self.data_user[user_id] = (phone, profile)
        self.history[user_id] = []
        self.next_id += 1

    async def create_loan_entry(self, phone: str, loan_entry: LoanEntry) -> None:
        """Создаёт новую запись о кредите.

        Проверяет уникальность loan_id для данного пользователя.
        Выбрасывает исключение DataNotFoundError, если пользователь не найден.
        Выбрасывает исключение DataConflictError, если запись с таким loan_id
        уже существует.
        """
        user_id = await self._find_user_id_by_phone(phone)
        if user_id is None:
            raise DataNotFoundError(
                f'Пользователь с номером телефона {phone} не найден'
            )

        for existing_loan_entry in self.history[user_id]:
            if existing_loan_entry.loan_id == loan_entry.loan_id:
                raise DataConflictError(
                    f'Запись с loan_id {loan_entry.loan_id} уже существует '
                    f'для пользователя с номером телефона {phone}'
                )

        self.history[user_id].append(loan_entry)

    async def update_user(self, phone: str, profile: Profile) -> None:
        """Обновляет профиль пользователя.

        Выбрасывает исключение DataNotFoundError, если пользователь не найден.
        """
        user_id = await self._find_user_id_by_phone(phone)
        if user_id is not None:
            self.data_user[user_id] = (phone, profile)
            return
        raise DataNotFoundError(f'Пользователь с номером телефона {phone} не найден')

    async def update_loan_entry(
        self, phone: str, loan_entry_update: LoanEntryUpdate
    ) -> None:
        """Обновляет существующую запись о займе.

        Для обновления используется метод model_copy с параметром
        update=loan_entry_update.model_dump(exclude_unset=True), что позволяет
        частично обновлять только те поля, которые явно переданы в loan_entry_update.
        Остальные поля исходной записи сохраняются без изменений.

        Выбрасывает исключение DataNotFoundError, если пользователь не найден
        или запись займа с указанным loan_id не существует.
        """
        user_id = await self._find_user_id_by_phone(phone)
        if user_id is None:
            raise DataNotFoundError(
                f'Пользователь с номером телефона {phone} не найден'
            )

        for existing_loan_id, existing_loan_entry in enumerate(self.history[user_id]):
            if existing_loan_entry.loan_id == loan_entry_update.loan_id:
                updated_entry = existing_loan_entry.model_copy(
                    update=loan_entry_update.model_dump(exclude_unset=True)
                )
                self.history[user_id][existing_loan_id] = updated_entry
                return

        raise DataNotFoundError(
            f'Запись с loan_id {loan_entry_update.loan_id} не найдена '
            f'для пользователя с номером телефона {phone}'
        )


async def populate_repository(user_repository: DataRepository) -> None:
    """Заполняет репозиторий тестовыми пользователями и кредитными записями.

    Создает трех пользователей с различными кредитами
    """
    profile_1 = Profile(
        age=25,
        monthly_income=50000,
        employment_type=EmploymentType.full_time,
        has_property=False)
    await user_repository.create_user('79990000001', profile_1)

    loan_1 = LoanEntry(
        loan_id='loan_20250101_001',
        product_name=ProductNameType.MicroLoan,
        amount=1000000,
        issue_date=date(2025, 1, 1),
        term_days=30,
        interest_rate_daily = Decimal('10.5'),
        status=StatusType.open,
        close_date=None,
    )
    loan_2 = LoanEntry(
        loan_id='loan_20250215_002',
        product_name=ProductNameType.PrimeCredit,
        amount=5000000,
        issue_date=date(2025, 2, 15),
        term_days=90,
        interest_rate_daily = Decimal('10.5'),
        status=StatusType.closed,
        close_date=date(2025, 5, 15),
    )
    await user_repository.create_loan_entry('79990000001', loan_1)
    await user_repository.create_loan_entry('79990000001', loan_2)

    profile_2 = Profile(
        age=30,
        monthly_income=150000,
        employment_type=EmploymentType.jobless,
        has_property=True)
    await user_repository.create_user('79990000002', profile_2)

    loan_2 = LoanEntry(
        loan_id='loan_20250215_001',
        product_name=ProductNameType.PrimeCredit,
        amount=5000000,
        issue_date=date(2025, 2, 15),
        term_days=90,
        interest_rate_daily = Decimal('10.5'),
        status=StatusType.closed,
        close_date=date(2025, 5, 15),
    )
    await user_repository.create_loan_entry('79990000002', loan_2)

    profile_3 = Profile(
        age=40,
        monthly_income=200000,
        employment_type=EmploymentType.freelance,
        has_property=True)
    await user_repository.create_user('79990000003', profile_3)
