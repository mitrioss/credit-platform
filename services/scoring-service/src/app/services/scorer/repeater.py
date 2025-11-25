
from common.schemas.product import Product

from app.config.rules_config import RepeaterRules
from app.domain.repeater import RepeaterData
from app.services.scorer.base import BaseScorer
from app.services.scorer.history import HistoryScorer


class RepeaterScorer(BaseScorer[RepeaterData]):
    """Сервис скоринга для повторных (repeater) клиентов."""

    def __init__(
            self,
            repeater_rules: RepeaterRules,
            history_scorer: HistoryScorer,
    ) -> None:
        super().__init__(repeater_rules)
        self.rules = repeater_rules
        self.history_scorer = history_scorer

    def score_and_select_product(
            self,
            data: RepeaterData,
            products: list[Product]
    ) -> Product | None:

        """Выполняет полный скоринг с учётом кредитной истории.

        Алгоритм:
        1. Проверка `auto_reject`.
        2. Суммирование профильного балла и балла истории.
        3. Сравнение с порогом MIN_SCORE
        4. Выбор продукта через.

        Returns:
            Product | None: Подходящий продукт или None при отказе.
        """

        profile_score = self.score_profile(data.profile)
        history_score = self.history_scorer.score_history(data.history)
        total_score = profile_score + history_score
        if total_score < self.rules.min_score:
            return None

        return self.select_product(total_score, products)
