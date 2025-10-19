from common.schemas.product import Product

from app.api.v1.schemas.user import EmploymentType, User
from app.services.scoring_rules import (
    AGE_RULES,
    EMPLOYMENT_RULES,
    INCOME_RULES,
    MIN_SCORE,
    PRODUCT_SCORE_RULES,
    PROPERTY_SCORE,
)


def select_product_by_score(score: int, products: list[Product]) -> Product | None:
    """
    Выбирает подходящий продукт из списка по баллам пользователя.
    Возвращает Product или None, если подходящего продукта нет.
    """
    product_name = None
    for min_score, max_score, name in PRODUCT_SCORE_RULES:
        if min_score <= score <= max_score:
            product_name = name
            break

    if not product_name:
        return None

    for p in products:
        if p.name == product_name:
            return p
    return None


def score_pioneer(user: User, products: list[Product]) -> Product | None:
    if not products:
        return None
    income = user.monthly_income * 100
    if (
        user.age < AGE_RULES[0][0]
        or income < INCOME_RULES[0][0]
        or user.employment_type == EmploymentType.jobless
    ):
        return None

    score = 0

    for min_age, max_age, points in AGE_RULES:
        if min_age <= user.age <= max_age:
            score += points
            break

    for min_income, max_income, points in INCOME_RULES:
        if min_income <= income <= max_income:
            score += points
            break

    score += EMPLOYMENT_RULES.get(user.employment_type, 0)

    if user.has_property:
        score += PROPERTY_SCORE

    if score < MIN_SCORE:
        return None

    return select_product_by_score(score, products)
