from common.schemas.user import User

from app.config.rules_config import PioneerRules
from app.services.attempts_service import AttemptsService
from app.services.checkers.base import BaseChecker
from app.services.checkers.constants import ReasonMessage


class PioneerChecker(BaseChecker[User]):
    """Выполняет antifraud-проверки для новых клиентов."""

    def __init__(
            self,
            pioneer_rules: PioneerRules,
            attempts_service: AttemptsService,
    ) -> None:
        super().__init__(pioneer_rules)
        self.rules = pioneer_rules
        self.attempts_service = attempts_service

    async def _limit_attempts_check(self, user_data: User, reasons: list[str]) -> None:
        """Проверяет, что клиент не превышает лимит попыток за n часов."""

        window_hours = self.rules.attempts_window_hours
        attempts = await self.attempts_service.get_attempts_count(user_data.phone)

        if attempts > self.rules.max_attempts_window_hours:
            reasons.append(
                ReasonMessage.ATTEMPTS_LIMIT.format(
                    attempts=attempts,
                    window_hours=window_hours,
                    max_attempts=self.rules.max_attempts_window_hours,
                )
            )

    def _min_income_with_property_check(
            self,
            user_data: User,
            reasons: list[str]
    ) -> None:
        """Проверяет минимальный доход для клиентов с недвижимостью."""

        if (
             user_data.has_property
             and user_data.monthly_income < self.rules.min_income_with_property
        ):
            reasons.append(
                ReasonMessage.PROPERTY_LOW_INCOME.format(
                    min_income=self.rules.min_income_with_property
                )
            )

    async def check(self, user_data: User) -> list[str]:
        """Запускает все проверки для нового клиента и собирает причины отказа.
        Args:
            user_data (User): Данные пользователя для проверки.
        Returns:
            reasons: Список причин отказа или пустой список.
        """

        reasons: list[str] = []

        self._check_min_age(user_data.age, reasons)
        self._check_min_income(user_data.monthly_income, reasons)
        self._check_employment(user_data.employment_type, reasons)

        await self._limit_attempts_check(user_data, reasons)
        self._min_income_with_property_check(user_data, reasons)

        return reasons
