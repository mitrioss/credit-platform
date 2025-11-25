from datetime import UTC, datetime, timedelta

from common.schemas.profile import Profile

from app.config.rules_config import RepeaterRules
from app.domain.loan import LoanEntry
from app.domain.profile_snapshot import ProfileSnapshot
from app.domain.repeater import RepeaterData
from app.services.checkers.base import BaseChecker
from app.services.checkers.constants import ReasonMessage


class RepeaterChecker(BaseChecker[RepeaterData]):
    """Выполняет набор проверок для повторных клиентов."""

    def __init__(self, repeater_rules: RepeaterRules):
        """Создает проверяющего c заданными правилами для повторных клиентов."""
        super().__init__(repeater_rules)
        self.rules = repeater_rules

    def _overdue_check(self, history: list[LoanEntry], reasons: list[str]) -> None:
        """Проверяет, есть ли в истории просроченные или длительно открытые займы.

        Критерии просрочки:
        - overdue == True,
        - открытая запись (`status == 'open'`) длится больше порогово значения.
        """

        today = datetime.now(UTC).date()
        overdue_flag = False
        for entry in history:
            open_status = (
                entry.status == 'open'
                and (today - entry.issue_date).days > self.rules.open_status_max_days
            )

            if open_status:
                reasons.append(
                    ReasonMessage.OPEN_TOO_LONG.format(
                        max_days=self.rules.open_status_max_days
                    )
                )

            if entry.overdue and not overdue_flag:
                overdue_flag = True
                reasons.append(ReasonMessage.OVERDUE)

    def _increase_income(
            self,
            current_profile: Profile,
            snapshot: ProfileSnapshot,
            reasons: list[str]
    ) -> None:
        """Фиксирует значительный рост дохода относительно последней заявки."""

        old = snapshot.monthly_income
        new = current_profile.monthly_income

        if old == 0:
            return

        increase_percent = round((new / old - 1) * 100)

        if new >= old * self.rules.income_increase_threshold:
            reasons.append(
                ReasonMessage.INCOME_JUMP.format(percent=increase_percent)
            )

    def _decrease_income(
            self,
            current_profile: Profile,
            snapshot: ProfileSnapshot,
            reasons: list[str]
    ) -> None:
        """Фиксирует значительное падение дохода относительно последней заявки."""

        old = snapshot.monthly_income
        new = current_profile.monthly_income

        if new == 0:
            return

        decrease_percent = round((old - new) / old * 100)

        if new <= old * self.rules.income_decrease_threshold:
            reasons.append(
                ReasonMessage.INCOME_DROP.format(
                    percent=abs(decrease_percent)
                )
            )

    def _change_employment_type(
            self,
            current_profile: Profile,
            snapshot: ProfileSnapshot,
            reasons: list[str]
    ) -> None:
        """Проверяет изменения статуса занятости на рискованные значения."""

        if (
            snapshot.employment_type == self.rules.employment_downgrade.from_
            and current_profile.employment_type in self.rules.employment_downgrade.to
        ):
            reasons.append(
                ReasonMessage.EMPLOYMENT_CHANGE.format(
                    from_=snapshot.employment_type,
                    to=current_profile.employment_type,
                )
            )

    def _change_profile_check(
            self,
            current_profile: Profile,
            history: list[LoanEntry],
            snapshot: ProfileSnapshot,
            reasons: list[str]
    ) -> None:
        """
        Сравнивает текущий профиль с последней заявкой
        и если она достаточно свежая запускает доп проверки.
        """

        today = datetime.now(UTC).date()
        last_entry = max(history, key=lambda x: x.issue_date)

        if today - last_entry.issue_date <= timedelta(
                days=self.rules.allowed_profile_change_days
        ):

            self._increase_income(current_profile, snapshot, reasons)
            self._decrease_income(current_profile, snapshot, reasons)
            self._change_employment_type(current_profile, snapshot, reasons)

    async def check(
            self,
            data: RepeaterData,
    ) -> list[str]:
        """Запускает все проверки для повторного клиента и собирает причины отказа.
        Args:
            current_profile (Profile): Текущий профиль пользователя.
            history (list[LoanEntry]): История займов пользователя.
            snapshot (list[Profile]): Снимок профиля пользователя.

        Returns:
            reasons: Список причин отказа или пустой список.
        """

        reasons: list[str] =  []
        current_profile, history, snapshot = data

        self._check_min_age(current_profile.age, reasons)
        self._check_min_income(current_profile.monthly_income, reasons)
        self._check_employment(current_profile.employment_type, reasons)

        self._overdue_check(history, reasons)
        self._change_profile_check(current_profile, history, snapshot, reasons)

        return reasons
