import logging
from datetime import UTC, datetime

from common.exceptions.exception import DataServiceUnavailableError
from common.schemas.loan import LoanEntry
from common.schemas.product import Product
from common.schemas.profile import Profile
from common.schemas.user import User
from common.schemas.user_data_request import UserDataRequest
from common.types.enums import StatusType

from app.clients.data_service_client import DataServiceClient
from app.domain.loan_record import LoanRecord

logger = logging.getLogger(__name__)


class DataServiceRepository:
    """Репозиторий для взаимодействия с data-service через клиент.

    Позволяет получать данные пользователя и историю займов, а также
    добавлять новых пользователей и записи о займах.
    """

    def __init__(self, data_service_client: DataServiceClient) -> None:
        """
        Инициализирует репозиторий с клиентом data-service.

        Args:
            data_service_client (DataServiceClient): Клиент для
            взаимодействия с data-service.
        """
        self.client = data_service_client

    async def get_user_data(self, phone: str) -> tuple[User, list[LoanRecord]] | None:
        """
        Получает профиль пользователя и его историю займов одним запросом.

        Args:
            phone (str): Телефон пользователя.

        Returns:
            tuple[User, list[LoanRecord]] | None: Кортеж с объектом пользователя
            и списком займов, либо None, если пользователь не найден.
        """
        resp = await self.client.get_user_data(phone)
        if not resp:
            return None

        profile_data = resp.get('profile')
        if not profile_data:
            return None
        user = User(phone=phone, **profile_data)

        history = resp.get('history', [])
        loan_records = [
            LoanRecord(
                product_name=entry['product_name'],
                amount=entry['amount'],
                term_days=entry['term_days'],
                issue_date=entry['issue_date'],
                status=entry['status'],
                close_date=entry.get('close_date')
            )
            for entry in history
        ]
        return user, loan_records

    async def add_user(self, user: User) -> None:
        """
        Создаёт нового пользователя в data-service.

        Args:
            user (User)
        """
        profile = Profile(
            age=user.age,
            monthly_income=user.monthly_income,
            employment_type=user.employment_type,
            has_property=user.has_property,
        )
        payload = UserDataRequest(phone=user.phone, profile=profile)
        await self.client.put_user_data(payload)

    async def add_loan_record(self, user: User, product: Product) -> None:
        """
        Добавляет новую запись о займе для пользователя.

        Args:
            user (User): Пользователь, для которого создаётся запись.
            product (Product): Продукт кредитного предложения.
        """
        timestamp = datetime.now(UTC).strftime('%Y%m%d%H%M%S')
        loan_id = f'loan_{user.phone}_{timestamp}'
        issue_date = datetime.now(UTC).date()

        loan_entry_payload = LoanEntry(
            loan_id = loan_id,
            product_name=product.name,
            amount=product.max_amount,
            term_days=product.term_days,
            interest_rate_daily=product.interest_rate_daily,
            status=StatusType.open,
            issue_date=issue_date,
            close_date=None
        )
        payload = UserDataRequest(phone=user.phone, loan_entry=loan_entry_payload)
        await self.client.put_user_data(payload)

    async def add_user_with_loan(self, user: User, product: Product) -> None:
        """Создаёт пользователя и сразу добавляет запись о займе одним PUT запросом."""
        timestamp = datetime.now(UTC).strftime('%Y%m%d%H%M%S')
        loan_id = f'loan_{user.phone}_{timestamp}'
        issue_date = datetime.now(UTC).date()

        profile = Profile(
            age=user.age,
            monthly_income=user.monthly_income,
            employment_type=user.employment_type,
            has_property=user.has_property,
        )

        loan_entry_payload = LoanEntry(
            loan_id=loan_id,
            product_name=product.name,
            amount=product.max_amount,
            term_days=product.term_days,
            interest_rate_daily=product.interest_rate_daily,
            status=StatusType.open,
            issue_date=issue_date,
            close_date=None,
        )

        payload = UserDataRequest(
            phone=user.phone,
            profile=profile,
            loan_entry=loan_entry_payload
        )

        try:
            resp = await self.client.put_user_data(payload)
            if resp.get('status_code', 201) != 201:
                raise Exception(f'Неожиданный ответ от data-service: {resp}')
        except Exception as e:
            logger.error(
                'Не удалось создать пользователя с записью о займе',
                exc_info=True
            )
            raise DataServiceUnavailableError('Data-service недоступен') from e
