import logging

from common.exceptions.exception import CacheUnavailableError, UserNotFoundError
from common.schemas.profile import Profile
from common.schemas.user import User
from common.types.enums import AntifraudDecisionType

from app.api.v1.schemas.responses import DecisionResponse
from app.data_sources.protocols.repository import RepositoryProtocol
from app.domain.repeater import RepeaterData
from app.services.attempts_service import AttemptsService
from app.services.checkers.pioneer import PioneerChecker
from app.services.checkers.repeater import RepeaterChecker

logger = logging.getLogger(__name__)


class AntifraudService:
    """Верхний слой — управляет проверками и операциями с репозиторием."""

    def __init__(
        self,
        attempt_service: AttemptsService,
        repository: RepositoryProtocol,
        pioneer_checker: PioneerChecker,
        repeater_checker: RepeaterChecker,
    ):
        self.attempt_service = attempt_service
        self.repository = repository
        self.pioneer_checker = pioneer_checker
        self.repeater_checker = repeater_checker

    async def pioneer_check(self, user_data: User) -> DecisionResponse:
        """Проверяет нового клиента по его данным."""

        logger.info(f'Pioneer check started for phone={user_data.phone}')

        try:
            await self.attempt_service.increment_attempt(user_data.phone)
        except CacheUnavailableError:
            raise

        reasons = await self.pioneer_checker.check(user_data)

        if reasons:
            logger.info(
                f'Pioneer check rejected for phone={user_data.phone}, reasons={reasons}'
            )
            return DecisionResponse(
                decision=AntifraudDecisionType.rejected, reasons=reasons
            )

        logger.info(f'Pioneer check passed for phone={user_data.phone}')
        return DecisionResponse(decision=AntifraudDecisionType.passed, reasons=[])

    async def repeater_check(
        self,
        phone: str,
        current_profile: Profile,
    ) -> DecisionResponse:
        """Проверяет повторного клиента по актуальному профилю и истории заявок."""

        logger.info(f'Repeater check started for phone={phone}')

        history = await self.repository.get_history_by_phone(phone)

        if not history:
            logger.error(
                f'Repeater check failed: loan history not found for phone={phone}'
            )
            raise UserNotFoundError(f'User with phone={phone} has no loan history')

        last_loan = max(history, key=lambda x: x.issue_date)

        snapshot = await self.repository.get_snapshot_by_loan_id(last_loan.loan_id)

        if not snapshot:
            logger.error(
                f'Repeater check failed: profile_snapshot not found for phone={phone}'
            )
            raise UserNotFoundError(f'User with phone={phone} has no profile_snapshot')

        repeater_data = RepeaterData(current_profile, history, snapshot)

        reasons = await self.repeater_checker.check(repeater_data)

        if reasons:
            logger.info(
                f'Repeater check rejected for phone={phone}, reasons={reasons}'
            )
            return DecisionResponse(
                decision=AntifraudDecisionType.rejected, reasons=reasons
            )

        logger.info(f'Repeater check passed for phone={phone}')
        return DecisionResponse(decision=AntifraudDecisionType.passed, reasons=[])
