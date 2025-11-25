

from common.schemas.loan import LoanEntry
from common.schemas.profile import Profile

from app.domain.repeater import RepeaterData
from app.external.clients.data_service_client import DataServiceClient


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

    async def get_user_data(self, phone: str) -> RepeaterData | None:
        """
        Получает профиль пользователя и его историю займов одним запросом.

        Args:
            phone (str): Телефон пользователя.

        Returns:
            RepeaterData | None: Кортеж с объектом пользователя
            и списком займов, либо None, если пользователь не найден.
        """

        resp = await self.client.get_user_data(phone)
        if not resp:
            return None

        profile_data = resp.get('profile')
        if not profile_data:
            return None

        profile = Profile(**profile_data)

        history_data = resp.get('history', [])

        history = [LoanEntry(**entry) for entry in history_data]

        return RepeaterData(profile, history)
