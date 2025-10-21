from abc import ABC, abstractmethod
from datetime import UTC, datetime, timedelta

from common.schemas.product import Product
from common.types.enums import EmploymentType

from app.api.v1.schemas.user import User
from common.types.enums import EmploymentType

from app.api.v1.schemas.user import User

from app.api.v1.schemas.user import EmploymentType, User
from app.api.v1.schemas.user import EmploymentType, User

from common.types.enums import EmploymentType

from app.api.v1.schemas.user import User

from common.types.enums import EmploymentType

from app.api.v1.schemas.user import User
from app.domain.loan_record import LoanRecord
from app.services.scoring_rules import (
    AGE_RULES,
    AMOUNT_RULES,
    EMPLOYMENT_RULES,
    HISTORY_SCORE,
    INCOME_RULES,
    PIONEER_MIN_SCORE,
    PIONEER_PRODUCT_SCORE_RULES,
    PROPERTY_SCORE,
    REPEATER_MIN_SCORE,
    REPEATER_PRODUCT_SCORE_RULES,
)


class LoanHistoryEvaluator:
    """Оценивает кредитную историю пользователя.

    Обеспечивает два основных поведения:
    - подсчёт очков за историю займов (метод `score_history`),
    - определение наличия просрочек для auto_reject (метод `has_overdue`).
    """

    def __init__(self, loan_records: list[LoanRecord] | None = None):
        self.loan_records = loan_records or []

    def score_history(self) -> int:
        """Вычисляет балл за кредитную историю пользователя.

        Логика оценки:
        - если нет записей — 0 баллов;
        - добавляет фиксированный HISTORY_SCORE, если первая запись старше года;
        - добавляет баллы в зависимости от суммы последнего займа.

        Returns:
            int: Суммарный балл за историю займов.
        """
        if not self.loan_records:
            return 0

        score = 0
        first_record = min(self.loan_records, key=lambda x: x.issue_date)
        last_record = max(self.loan_records, key=lambda x: x.issue_date)
        amount = last_record.amount
        today = datetime.now(UTC).date()

        if (today - first_record.issue_date).days > 365:
            score += HISTORY_SCORE

        for min_amount, max_amount, points in AMOUNT_RULES:
            if min_amount <= amount <= max_amount:
                score += points
                break

        return score

    def has_overdue(self) -> bool:
        """Проверяет, есть ли в истории просроченные или длительно открытые займы.

        Критерии просрочки:
        - запись закрыта позже, чем issue_date + term_days (явная просрочка),
        - открытая запись (`status == 'open'`) длится более 180 дней.

        Returns:
            bool: True, если найдена хотя бы одна просрочка, иначе False.
        """
        today = datetime.now(UTC).date()
        for record in self.loan_records:
            overdue = (
                record.close_date is not None
                and record.close_date > record.issue_date + timedelta(
                    days=record.term_days
                )
            )
            if (
                (
                    record.status == 'open'
                    and (today - record.issue_date).days > 180
                )
                or overdue
            ):
                return True
        return False


class BaseScoringService(ABC):
    """Абстрактный базовый сервис скоринга.

    Предоставляет общую логику подсчёта баллов по профилю пользователя и
    утилиты для выбора продукта по правилам. Наследники должны реализовать
    метод `score` и, при необходимости, переопределить `auto_reject`.

    Атрибуты класса (константы правил) берутся из `app.services.scoring_rules`:
        AGE_RULES, INCOME_RULES, EMPLOYMENT_RULES, PROPERTY_SCORE
    """

    AGE_RULES = AGE_RULES
    INCOME_RULES = INCOME_RULES
    EMPLOYMENT_RULES = EMPLOYMENT_RULES
    PROPERTY_SCORE = PROPERTY_SCORE

    def __init__(self, user: User, products: list[Product]):
        """Инициализирует сервис с пользователем и списком доступных продуктов."""
        self.user = user
        self.products = products

    @abstractmethod
    def auto_reject(self) -> bool:
        """Проверка условий автоматического отказа.

        Базовая реализация не делает автоматического отказа и предназначена для
        переопределения в подклассах. Возвращает True если пользователь автоматически
        отклоняется (например, по возрасту или другим жёстким критериям).

        Returns:
            bool: True для автоматического отказа, иначе False.
        """

    def score_profile(self) -> int:
        """Подсчёт баллов профиля (общий для всех клиентов).

        Суммирует баллы за возраст, доход, тип занятости и наличие недвижимости.
        Замечание: `monthly_income` умножается на 100 что бы зарплату в рублях
        перевести в копейки.

        Returns:
            int: Балл профиля пользователя.
        """
        score = 0
        income = self.user.monthly_income * 100

        for min_age, max_age, points in self.AGE_RULES:
            if min_age <= self.user.age <= max_age:
                score += points
                break

        for min_income, max_income, points in self.INCOME_RULES:
            if min_income <= income <= max_income:
                score += points
                break

        score += self.EMPLOYMENT_RULES.get(self.user.employment_type, 0)
        if self.user.has_property:
            score += self.PROPERTY_SCORE

        return score

    def select_product(
            self,
            score: int,
            rules: list[tuple[int, str]]
    ) -> Product | None:
        """Выбирает продукт по таблице правил соответствия баллов.

        При наличии нескольких подходящих правил выбирается то, которое имеет
        наибольший пороговый балл (min_score). Это гарантирует, что клиент
        получит лучший доступный для него продукт.

        Пример:
            При score = 8 и правилах [(5, 'Basic'), (7, 'Premium')]:
            - Basic подходит (8 >= 5)
            - Premium подходит (8 >= 7)
            - Выбирается Premium, т.к. у него больший пороговый балл (7 > 5)

        Args:
            score (int): Набранные пользователем баллы.
            rules (list[tuple[int, str]]): (min_score, product_name),

        Returns:
            Product | None: Подходящий продукт с максимальным пороговым баллом
                          или None, если подходящих продуктов нет.
        """
        products_by_name: dict[str, Product] = {p.name: p for p in self.products}
        best_product = None
        best_score = -1

        for min_score, product_name in rules:
            product = products_by_name.get(product_name)
            if product and score >= min_score and min_score > best_score:
                best_product = product
                best_score = min_score

        return best_product

    @abstractmethod
    def score(self) -> Product | None:
        """Главный метод — полный процесс скоринга.

        Должен быть реализован в подклассах. Ожидается, что реализация
        выполнит проверку `auto_reject`, вычислит профильный/исторический
        балл и применит `select_product` для выбора продукта.

        Returns:
            Product | None: Выбранный продукт или None при отказе.
        """


class PioneerScoringService(BaseScoringService):
    """Сервис скоринга для новых (pioneer) клиентов."""

    PRODUCT_SCORE_RULES = PIONEER_PRODUCT_SCORE_RULES
    MIN_SCORE = PIONEER_MIN_SCORE

    def auto_reject(self) -> bool:
        """Проверка условий автоматического отказа для новых клиентов.

        Условия отказа:
        - возраст меньше минимального порога в AGE_RULES,
        - доход ниже минимального порога в INCOME_RULES,
        - статус занятости — безработный (EmploymentType.jobless).

        Returns:
            bool: True если требуется автоматический отказ, иначе False.
        """
        income = self.user.monthly_income * 100
        return (
            self.user.age < self.AGE_RULES[0][0]
            or income < self.INCOME_RULES[0][0]
            or self.user.employment_type == EmploymentType.jobless
        )

    def score(self) -> Product | None:
        """Выполняет полный скоринг для нового клиента.

        Последовательность:
        1. Проверка `auto_reject` — при истинном результате возвращается None.
        2. Вычисление профильного балла.
        3. Сравнение с MIN_SCORE — при недостатке баллов возвращается None.
        4. Выбор продукта через по правилам PIONEER_PRODUCT_SCORE_RULES.

        Returns:
            Product | None: Подходящий продукт или None при отказе.
        """

        if self.auto_reject():
            return None

        total_score = self.score_profile()
        if total_score < self.MIN_SCORE:
            return None

        return self.select_product(total_score, self.PRODUCT_SCORE_RULES)


class RepeaterScoringService(BaseScoringService):
    """Сервис скоринга для повторных (repeater) клиентов."""

    PRODUCT_SCORE_RULES = REPEATER_PRODUCT_SCORE_RULES
    MIN_SCORE = REPEATER_MIN_SCORE

    def __init__(
        self,
        user: User,
        products: list[Product],
        loan_records: list[LoanRecord]
    ):
        """Инициализация сервиса с историей займов.

        Args:
            user (User): Объект пользователя.
            products (list[Product]): Список доступных продуктов.
            loan_records (list[LoanRecord]): История займов пользователя.
        """
        super().__init__(user, products)
        self.history_evaluator = LoanHistoryEvaluator(loan_records)

    def auto_reject(self) -> bool:
        """Проверка автоматического отказа для повторных клиентов.

        Условия отказа:
        - возраст ниже минимального порога;
        - наличие просрочек в кредитной истории.

        Returns:
            bool: True если требуется автоматический отказ, иначе False.
        """
        return (
            self.user.age < self.AGE_RULES[0][0]
            or self.history_evaluator.has_overdue()
        )

    def score(self) -> Product | None:
        """Выполняет полный скоринг с учётом кредитной истории.

        Алгоритм:
        1. Проверка `auto_reject`.
        2. Суммирование профильного балла и балла истории (`score_history`).
        3. Сравнение с порогом MIN_SCORE и выбор продукта через `select_product`.

        Returns:
            Product | None: Подходящий продукт или None при отказе.
        """
        if self.auto_reject():
            return None

        total_score = self.score_profile() + self.history_evaluator.score_history()
        if total_score < self.MIN_SCORE:
            return None

        return self.select_product(total_score, self.PRODUCT_SCORE_RULES)
