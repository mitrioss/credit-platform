from abc import ABC, abstractmethod

from common.schemas.product import Product
from common.schemas.profile_interface import ProfileInterface

from app.config.rules_config import CommonRules, RangePoints


class BaseScorer[T](ABC):
    """Абстрактный базовый сервис скоринга клиентов."""

    def __init__(self, common_rules: CommonRules):
        self.common_rules = common_rules

        self.product_rules: list[tuple[int, str]] = [
            (rule.min_score, rule.product)
            for rule in common_rules.product_mapping
            if rule.product is not None
        ]

    @staticmethod
    def _apply_range_rules(value: int, rules: list[RangePoints]) -> int:
        """
        Универсальный метод применения правил в формате RangePoints.
        """

        for r in rules:
            if (r.min is None or value >= r.min) and \
               (r.max is None or value <= r.max):
                return r.points
        return 0


    def score_profile(self, user: ProfileInterface) -> int:
        """Подсчёт баллов профиля (общий для всех клиентов).

        Суммирует баллы за возраст, доход, тип занятости и наличие недвижимости.

        Returns:
            int: Балл профиля пользователя.
        """

        score = 0

        score = 0
        score += self._apply_range_rules(user.age, self.common_rules.age)
        score += self._apply_range_rules(user.monthly_income, self.common_rules.income)
        score += self.common_rules.employment.get(user.employment_type, 0)

        if user.has_property:
            score += self.common_rules.property

        return score

    def select_product(
            self,
            score: int,
            products: list[Product],
    ) -> Product | None:
        """Выбирает продукт по таблице правил соответствия баллов.

        При наличии нескольких подходящих правил выбирается то, которое имеет
        наибольший пороговый балл (min_score). Это гарантирует, что клиент
        получит лучший доступный для него продукт.

        Args:
            score (int): Набранные пользователем баллы.
            products (list[Product]): Кредитные продукты пользователя
        Returns:
            Product | None: Подходящий продукт с максимальным пороговым баллом
                          или None, если подходящих продуктов нет.
        """

        products_by_name: dict[str, Product] = {p.name: p for p in products}
        best_product = None
        best_threshold = -1

        for min_score, product_name in self.product_rules:
            product = products_by_name.get(product_name)
            if not product:
                continue

            if score >= min_score and min_score > best_threshold:
                best_product = product
                best_threshold = min_score

        return best_product

    @abstractmethod
    def score_and_select_product(
        self,
        user: T,
        products: list[Product]
    ) -> Product | None:
        """Запускает скоринг и возвращает список продуктов."""
        ...
