from abc import ABC, abstractmethod

from app.config.rules_config import CommonRules
from app.services.checkers.constants import ReasonMessage


class BaseChecker[T](ABC):
    """Базовый класс для всех проверок скоринга.

    Содержит стандартные проверки и общий интерфейс.
    Наследники реализуют метод `check()`, вызывающий нужные
    приватные проверки и возвращающий список причин отказа.
    """

    def __init__(self, common_rules: CommonRules):
        self.common_rules = common_rules

    def _check_min_age(self, age: int, reasons: list[str]) -> None:
        """Проверяет, что возраст клиента не ниже минимального порога."""

        if age < self.common_rules.min_age:
            reasons.append(
                ReasonMessage.MIN_AGE.format(
                    min_age=self.common_rules.min_age
                )
            )

    def _check_min_income(self, income: int, reasons: list[str]) -> None:
        """Проверяет, что ежемесячный доход клиента не ниже минимального порога."""

        if income < self.common_rules.min_monthly_income:
            reasons.append(
                ReasonMessage.MIN_INCOME.format(
                    min_income=self.common_rules.min_monthly_income
                )
            )

    def _check_employment(self, emp: str, reasons: list[str]) -> None:
        """Проверяет, что статус занятости клиента не в списке недопустимых."""

        if emp in self.common_rules.disallowed_employment_types:
            reasons.append(
                ReasonMessage.DISALLOWED_EMPLOYMENT.format(
                    emp=emp
                )
            )

    @abstractmethod
    async def check(self, data: T) -> list[str]:
        """Запускает проверки и возвращает список причин отказа."""
        ...
