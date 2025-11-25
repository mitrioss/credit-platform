from decimal import Decimal

import pytest
from common.schemas.product import Product
from common.schemas.user import User
from common.types.enums import EmploymentType, ProductNameType

from app.config.rules_config import PioneerRules, ProductRule, RangePoints
from app.services.scorer.pioneer import PioneerScorer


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
    expected_score,
    pioneer_rules
):
    scorer = PioneerScorer(pioneer_rules)
    user = User(
        phone=phone,
        age=age,
        monthly_income=monthly_income,
        employment_type=employment_type,
        has_property=has_property
    )

    assert scorer.score_profile(user) == expected_score


def test_score_and_select_product_accepts_when_score_enough(pioneer_rules):
    scorer = PioneerScorer(pioneer_rules)
    user = User(
        phone='79990000002',
        age=30,
        monthly_income=60_000,
        employment_type=EmploymentType.full_time,
        has_property=True,
    )
    products = [
        Product(
            name=ProductNameType.MicroLoan,
            max_amount=100_000,
            term_days=30,
            interest_rate_daily=Decimal('1.0'),
        ),
        Product(
            name=ProductNameType.QuickMoney,
            max_amount=200_000,
            term_days=60,
            interest_rate_daily=Decimal('1.5'),
        ),
        Product(
            name=ProductNameType.ConsumerLoan,
            max_amount=300_000,
            term_days=90,
            interest_rate_daily=Decimal('2.0'),
        ),
    ]

    selected = scorer.score_and_select_product(user, products)

    assert selected is not None
    assert selected.name == ProductNameType.ConsumerLoan


def test_score_and_select_product_rejects_when_score_low():
    low_rules = PioneerRules(
        age=[RangePoints(min=18, max=None, points=0)],
        income=[RangePoints(min=0, max=None, points=0)],
        employment={},
        property=0,
        min_score=5,
        product_mapping=[
            ProductRule(min_score=0, product=None),
            ProductRule(min_score=5, product=ProductNameType.MicroLoan),
        ],
    )
    scorer = PioneerScorer(low_rules)
    user = User(
        phone='79990000003',
        age=18,
        monthly_income=10_000,
        employment_type=EmploymentType.freelance,
        has_property=False,
    )
    products = [
        Product(
            name=ProductNameType.MicroLoan,
            max_amount=50_000,
            term_days=30,
            interest_rate_daily=Decimal('1.5'),
        )
    ]

    assert scorer.score_and_select_product(user, products) is None
