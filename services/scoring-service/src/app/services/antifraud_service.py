import logging

from common.schemas.antifraud_request import PioneerRequest, RepeaterRequest
from common.schemas.profile import Profile
from common.schemas.user import User
from common.types.enums import AntifraudDecisionType

from app.external.clients.antifraud_service_client import AntifraudServiceClient

logger = logging.getLogger(__name__)

class AntifraudService:
    """Сервис для работы с antifraud-service."""

    def __init__(self, client: AntifraudServiceClient):
        self.client = client

    async def check_pioneer(self, user: User) -> bool:
        """Проверка pioneer через antifraud-service."""

        logger.info(f'[ANTIFRAUD] Pioneer check for phone={user.phone}')

        req = PioneerRequest(user_data=user)
        resp = await self.client.pioneer_check(req)

        logger.info(
            f'[ANTIFRAUD] Pioneer response for {user.phone}: '
            f'decision={resp.decision}'
        )

        return resp.decision != AntifraudDecisionType.rejected

    async def check_repeater(self, phone: str, current_profile: Profile) -> bool:
        """Проверка repeater через antifraud-service."""

        logger.info(f'[ANTIFRAUD] Repeater check for phone={phone}')

        req = RepeaterRequest(phone=phone, current_profile=current_profile)
        resp = await self.client.repeater_check(req)

        logger.info(
            f'[ANTIFRAUD] Repeater response for {phone}: '
            f'decision={resp.decision}'
        )

        return resp.decision != AntifraudDecisionType.rejected

