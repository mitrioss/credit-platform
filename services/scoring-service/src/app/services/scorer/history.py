from datetime import UTC, datetime

from common.schemas.loan import LoanEntry

from app.config.rules_config import RangePoints, RepeaterRules


class HistoryScorer:
    """Оценивает кредитную историю пользователя."""

    def __init__(self, repeater_rules: RepeaterRules):
        self.rules = repeater_rules

    @staticmethod
    def _apply_range_rules(value: int, rules: list[RangePoints]) -> int:
        """Метод применения правил RangePoints."""
        for rule in rules:
            if (rule.min is None or value >= rule.min) and \
               (rule.max is None or value <= rule.max):
                return rule.points
        return 0

    def score_history(self, history: list[LoanEntry] | None = None) -> int:
        """Вычисляет балл за кредитную историю пользователя.

        Логика оценки:
        - если нет записей — 0 баллов;
        - добавляет фиксированный HISTORY_SCORE, если первая запись старше года;
        - добавляет баллы в зависимости от суммы последнего займа.

        Returns:
            int: Суммарный балл за историю займов.
        """

        if not history:
            return 0

        first_entry = min(history, key=lambda x: x.issue_date)
        last_entry = max(history, key=lambda x: x.issue_date)

        score = 0

        today = datetime.now(UTC).date()
        if (today - first_entry.issue_date).days > 365:
            score += self.rules.history_age_points

        score += self._apply_range_rules(
            last_entry.amount,
            self.rules.last_loan_amount
        )

        return score
