from datetime import date

import pytest
from common.types.enums import EmploymentType

from app.api.v1.schemas.user import User
from app.domain.loan_record import LoanRecord
from app.services.scoring_users import (
    LoanHistoryEvaluator,
    PioneerScoringService,
    RepeaterScoringService,
)


@pytest.mark.parametrize(
    ('phone', 'age', 'monthly_income', 'employment_type', 'has_property'),
    [
        ('79123456789', 17, 50_000, EmploymentType.full_time, True), # возраст < 18
        ('79123456788', 26, 9_999, EmploymentType.full_time, True),  # доход < 10_000
        ('79123456787', 26, 50_000, EmploymentType.jobless, True),   # безработный
    ]
)
def test_auto_reject_pioneer(
    phone,
    age,
    monthly_income,
    employment_type,
    has_property,
):
    user = User(
        phone=phone,
        age=age,
        monthly_income=monthly_income,
        employment_type=employment_type,
        has_property=has_property
    )

    scorer = PioneerScoringService(user, [])

    assert scorer.auto_reject()

def test_auto_reject_repeater(test_user):
    test_user.age=17

    scorer = RepeaterScoringService(test_user, [], loan_records=[])

    assert scorer.auto_reject()

@pytest.mark.parametrize(
        ('product_name', 'amount', 'issue_date', 'term_days', 'status', 'close_date'),
        [
            ('LoyaltyLoan', 100_000_00, date(2024, 10, 10), 30, 'open', None), # Кредиту больше 180 дней
            ('LoyaltyLoan', 100_000_00, date(2024, 10, 10), 30, 'closed', date(2024, 11, 10)), # Просроченный кредит
        ]
)
def test_auto_reject_repeater_loan_hisotry(
    test_user,
    product_name,
    amount,
    issue_date,
    term_days,
    status,
    close_date,
):
    loan_records = [
        LoanRecord(
        product_name = product_name,
        amount = amount,
        issue_date = issue_date,
        term_days = term_days,
        status = status,
        close_date = close_date,
        )
    ]

    scorer = RepeaterScoringService(test_user, [], loan_records)

    assert scorer.auto_reject()

@pytest.mark.parametrize(
    ('phone', 'age', 'monthly_income', 'employment_type', 'has_property', 'expected_score'),
    [
        pytest.param('79123456789', 18, 10_000, EmploymentType.full_time, True, 7, id='min_age_min_income'),
        pytest.param('79123456789', 19, 50_000, EmploymentType.full_time, True, 9, id='age_19_high_income'),
        pytest.param('79123456789', 25, 50_000, EmploymentType.full_time, True, 9, id='age_25_high_income'),
        pytest.param('79123456789', 26, 50_000, EmploymentType.full_time, True, 11, id='age_26'),
        pytest.param('79123456789', 27, 50_000, EmploymentType.full_time, True, 11, id='age_27'),
        pytest.param('79123456789', 39, 50_000, EmploymentType.full_time, True, 11, id='age_39'),
        pytest.param('79123456789', 40, 50_000, EmploymentType.full_time, True, 11, id='age_40'),
        pytest.param('79123456789', 41, 50_000, EmploymentType.full_time, True, 10, id='age_41'),
        pytest.param('79123456789', 18, 10_001, EmploymentType.full_time, True, 7, id='income_10001'),
        pytest.param('79123456789', 18, 29_999, EmploymentType.full_time, True, 7, id='income_29999'),
        pytest.param('79123456789', 18, 30_000, EmploymentType.full_time, True, 8, id='income_30000'),
        pytest.param('79123456789', 18, 30_001, EmploymentType.full_time, True, 8, id='income_30001'),
        pytest.param('79123456789', 18, 49_999, EmploymentType.full_time, True, 8, id='income_49999'),
        pytest.param('79123456789', 18, 50_000, EmploymentType.full_time, True, 9, id='income_50000'),
        pytest.param('79123456789', 18, 50_001, EmploymentType.full_time, True, 9, id='income_50001'),
        pytest.param('79123456789', 18, 31_000, EmploymentType.freelance, True, 6, id='freelance'),
        pytest.param('79123456789', 18, 50_000, EmploymentType.full_time, False, 7, id='no_property_score_7'),
    ]
)
def test_score_profile(
    phone,
    age,
    monthly_income,
    employment_type,
    has_property,
    expected_score
):
    user = User(
        phone=phone,
        age=age,
        monthly_income=monthly_income,
        employment_type=employment_type,
        has_property=has_property
    )

    scorer = PioneerScoringService(user, [])

    assert scorer.score_profile() == expected_score

@pytest.mark.parametrize(
    ('product_name', 'amount', 'issue_date', 'term_days', 'status', 'close_date', 'expected_score'),
    [
        pytest.param('LoyaltyLoan', 49_999_00, date(2024, 10, 10), 30, 'closed', date(2025, 10, 10), 4, id='amount_49_999'),
        pytest.param('LoyaltyLoan', 50_000_00, date(2025, 10, 10), 30, 'closed', date(2025, 10, 10), 2, id='amount_50_000'),
        pytest.param('LoyaltyLoan', 50_001_00, date(2025, 10, 10), 30, 'closed', date(2025, 10, 10), 2, id='amount_50_001'),
        pytest.param('LoyaltyLoan', 99_999_00, date(2025, 10, 10), 30, 'closed', date(2025, 10, 10), 2, id='amount_99_999'),
        pytest.param('LoyaltyLoan', 100_000_00, date(2025, 10, 10), 30, 'closed', date(2025, 10, 10), 3, id='amount_100_000'),
        pytest.param('LoyaltyLoan', 100_001_00, date(2025, 10, 10), 30, 'closed', date(2025, 10, 10), 3, id='amount_100_001'),
    ]
)
def test_score_history(
    product_name,
    amount,
    issue_date,
    term_days,
    status,
    close_date,
    expected_score
):
    records = [
        LoanRecord(
        product_name = product_name,
        amount = amount,
        issue_date = issue_date,
        term_days = term_days,
        status = status,
        close_date = close_date,
        )
    ]

    evaluator = LoanHistoryEvaluator(records)

    assert evaluator.score_history() == expected_score

@pytest.mark.parametrize(
    ('score', 'expected_name'),
    [
        pytest.param(5, 'MicroLoan', id='score_5_MicroLoan'),
        pytest.param(6, 'MicroLoan', id='score_6_MicroLoan'),
        pytest.param(7, 'QuickMoney', id='score_7_QuickMoney'),
        pytest.param(8, 'QuickMoney', id='score_8_QuickMoney'),
        pytest.param(9, 'ConsumerLoan', id='score_9_ConsumerLoan'),
        pytest.param(10, 'ConsumerLoan', id='score_10_ConsumerLoan'),
    ]
)
def test_select_product_pioneer(test_user, score, expected_name, products_list):
    scorer = PioneerScoringService(test_user, products_list)

    product = scorer.select_product(score, scorer.PRODUCT_SCORE_RULES)

    assert product is not None
    assert product.name == expected_name

@pytest.mark.parametrize(
    ('score', 'expected_name'),
[
        pytest.param(6, 'LoyaltyLoan', id='score_6_LoyaltyLoan'),
        pytest.param(7, 'LoyaltyLoan', id='score_7_LoyaltyLoan'),
        pytest.param(8, 'AdvantagePlus', id='score_8_AdvantagePlus'),
        pytest.param(9, 'AdvantagePlus', id='score_9_AdvantagePlus'),
        pytest.param(10, 'PrimeCredit', id='score_10_PrimeCredit'),
        pytest.param(11, 'PrimeCredit', id='score_11_PrimeCredit'),
    ]
)
def test_select_product_repeater(test_user, score, expected_name, products_list):
    scorer = RepeaterScoringService(test_user, products_list, [])

    product = scorer.select_product(score, scorer.PRODUCT_SCORE_RULES)

    assert product is not None
    assert product.name == expected_name

def test_select_product_no_products(test_user):
    scorer = PioneerScoringService(test_user, [])

    assert scorer.select_product(6, scorer.PRODUCT_SCORE_RULES) is None
