from common.schemas.product import Product
from common.schemas.user import User

from app.config.rules_config import PioneerRules
from app.services.scorer.base import BaseScorer


class PioneerScorer(BaseScorer[User]):
    """Сервис скоринга для pioneer."""

    def __init__(self, pioneer_rules: PioneerRules) -> None:
        super().__init__(pioneer_rules)
        self.rules = pioneer_rules

    def score_and_select_product(
            self,
        user: User,
        products: list[Product]
    ) -> Product | None:
        """Выполняет полный скоринг для нового клиента.

        Последовательность:
        1. Вычисление профильного балла.
        2. Сравнение с MIN_SCORE — при недостатке баллов возвращается None.
        3. Выбор продукта.

        Returns:
            Product | None: Подходящий продукт или None при отказе.
        """

        total_score = self.score_profile(user)
        if total_score < self.rules.min_score:
            return None

        return self.select_product(total_score, products)
