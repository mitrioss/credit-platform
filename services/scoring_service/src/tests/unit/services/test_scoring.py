import pytest

from app.api.v1.schemas.user import EmploymentType, User
from app.services.scoring import score_pioneer, select_product_by_score


@pytest.mark.parametrize(
    ('score', 'expected_name'),
    [
        (5, 'MicroLoan'),
        (6, 'MicroLoan'),
        (7, 'QuickMoney'),
        (8, 'QuickMoney'),
        (9, 'ConsumerLoan'),
        (15, 'ConsumerLoan'),
        (100, 'ConsumerLoan'),
    ]
)
def test_select_product_by_score_valid(products_list, score, expected_name):
    product = select_product_by_score(score, products_list)
    assert product is not None
    assert product.name == expected_name

@pytest.mark.parametrize(
    'score',
    [0, -5, 4]
)
def test_select_product_by_score_invalid(products_list, score):
    product = select_product_by_score(score, products_list)
    assert product is None

def test_select_product_by_score_no_products():
    assert select_product_by_score(5, []) is None

@pytest.mark.parametrize(
    ('phone', 'age', 'monthly_income', 'employment_type', 'has_property'),
    [
        ('79123456789', 17, 50_000, EmploymentType.full_time, True), # возраст < 18
        ('79123456788', 26, 5_000, EmploymentType.full_time, True),  # доход < 10_000
        ('79123456787', 26, 50_000, EmploymentType.jobless, True),   # безработный
    ]
)
def test_score_pioneer_immediate_reject(
    phone,
    age,
    monthly_income,
    employment_type,
    has_property,
    products_list
    ):
    user = User(
        phone=phone,
        age=age,
        monthly_income=monthly_income,
        employment_type=employment_type,
        has_property=has_property
    )
    result = score_pioneer(user, products_list)
    assert result is None

@pytest.mark.parametrize(
    ('phone', 'age', 'monthly_income', 'employment_type', 'has_property'),
    [
        ('79123456789', 18, 50_000, EmploymentType.full_time, True),  # score = 9
        ('79123456789', 19, 50_000, EmploymentType.full_time, True),  # score = 9
        ('79123456789', 25, 50_000, EmploymentType.full_time, True),  # score = 9
        ('79123456789', 26, 50_000, EmploymentType.full_time, True),  # score = 11
        ('79123456789', 27, 50_000, EmploymentType.full_time, True),  # score = 11
        ('79123456789', 40, 50_000, EmploymentType.full_time, True),  # score = 11
        ('79123456789', 41, 50_000, EmploymentType.full_time, True),  # score = 10
        ('79123456789', 18, 10_000, EmploymentType.full_time, True),  # score = 7
        ('79123456789', 18, 10_001, EmploymentType.full_time, True),  # score = 7
        ('79123456789', 18, 29_999, EmploymentType.full_time, True),  # score = 7
        ('79123456789', 18, 30_000, EmploymentType.full_time, True),  # score = 8
        ('79123456788', 18, 30_001, EmploymentType.full_time, True),  # score = 8
        ('79123456789', 18, 49_999, EmploymentType.full_time, True),  # score = 8
        ('79123456789', 18, 50_000, EmploymentType.full_time, True),  # noqa: PT014 score = 9
        ('79123456789', 18, 50_001, EmploymentType.full_time, True),  # score = 9
        ('79123456788', 18, 31_000, EmploymentType.freelance, True),  # score = 6
        ('79123456788', 18, 50_000, EmploymentType.full_time, False), # score = 7
    ]

)
def test_score_pioneer_accepted(
    phone,
    age,
    monthly_income,
    employment_type,
    has_property,
    products_list
    ):
    user = User(
        phone=phone,
        age=age,
        monthly_income=monthly_income,
        employment_type=employment_type,
        has_property=has_property
    )
    result = score_pioneer(user, products_list)
    assert result is not None
