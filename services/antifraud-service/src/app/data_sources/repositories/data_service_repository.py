
from app.domain.loan import LoanEntry
from app.domain.profile_snapshot import ProfileSnapshot
from app.external.clients.data_service_client import DataServiceClient


class DataServiceRepository:
    """Репозиторий, предоставляющий доступ к данным из data-service.

    Args:
        data_service_client (DataServiceClient): клиент для обращения к data-service.
    """

    def __init__( self, data_service_client: DataServiceClient) -> None:
        self.client = data_service_client

    async def get_history_by_phone(self, phone: str) -> list[LoanEntry] | None:
        """Получить данные истории пользователя по номеру телефона из data-service.

        Args:
            phone (str): номер телефона пользователя.

        Returns:
            LoanEntry | None: данные истории пользователя или None, если не найден.
        """

        data = await self.client.get_user_data(phone)

        if data is None:
            return None

        history = data.get('history', [])

        return [LoanEntry(**entry) for entry in history]

    async def get_snapshot_by_loan_id(self, loan_id: str) -> ProfileSnapshot | None:
        """Получить снимок профиля по идентификатору займа из data-service.

        Args:
            loan_id (int): идентификатор займа.
        Returns:
            ProfileSnapshot | None: снимок профиля или None, если не найден.
        """

        data = await self.client.get_loan_snapshot(loan_id)

        if data is None:
            return None

        return ProfileSnapshot(**data)
