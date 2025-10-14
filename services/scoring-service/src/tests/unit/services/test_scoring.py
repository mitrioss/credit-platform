import pytest

from app.api.v1.schemas.user import EmploymentType, User
from app.domain.loan_record import LoanRecord
from app.services.scoring import check_auto_rejection, score_history, score_pioneer, score_profile, select_product_by_score
from datetime import date

from common.types.flow import FlowType


@pytest.mark.parametrize(
    ('phone', 'age', 'monthly_income', 'employment_type', 'has_property'),
    [
        ('79123456789', 17, 50_000, EmploymentType.full_time, True), # возраст < 18
        ('79123456788', 26, 9_999, EmploymentType.full_time, True),  # доход < 10_000
        ('79123456787', 26, 50_000, EmploymentType.jobless, True),   # безработный
    ]
)
def test_check_auto_rejection_pioneer(
    phone,
    age,
    monthly_income,
    employment_type,
    has_property
    ):
    user = User(
        phone=phone,
        age=age,
        monthly_income=monthly_income,
        employment_type=employment_type,
        has_property=has_property
    )
    
    result = check_auto_rejection(FlowType.pioneer, user)
    
    assert result 

def test_check_auto_rejection_repeater(test_user):
    test_user.age=17

    result = check_auto_rejection(FlowType.repeater, test_user)

    assert result

@pytest.mark.parametrize(
        ('product_name', 'amount', 'issue_date', 'term_days', 'status', 'close_date'),
        [
            ('LoyaltyLoan', 100_000_00, date(2024, 10, 10), 30, 'open', None),
            ('LoyaltyLoan', 100_000_00, date(2024, 10, 10), 30, 'closed', date(2024, 11, 10)),
        ]
)
def test_score_repeater_load_records_immediate_reject(
    product_name, 
    amount,
    issue_date,
    term_days,
    status,
    close_date,
    test_user
    ):
    load_records = [
        LoanRecord(
        product_name = product_name,
        amount = amount,
        issue_date = issue_date,
        term_days = term_days,
        status = status,
        close_date = close_date,
        )
    ]
    
    result = check_auto_rejection(FlowType.repeater, test_user, load_records)

    assert result

@pytest.mark.parametrize(
    ('phone', 'age', 'monthly_income', 'employment_type', 'has_property', 'score'),
    [
        ('79123456789', 18, 10_000, EmploymentType.full_time, True, 7),  # score = 7
        ('79123456789', 19, 50_000, EmploymentType.full_time, True, 9),  # score = 9
        ('79123456789', 25, 50_000, EmploymentType.full_time, True, 9),  # score = 9
        ('79123456789', 26, 50_000, EmploymentType.full_time, True, 11),  # score = 11
        ('79123456789', 27, 50_000, EmploymentType.full_time, True, 11),  # score = 11
        ('79123456789', 39, 50_000, EmploymentType.full_time, True, 11),  # score = 11
        ('79123456789', 40, 50_000, EmploymentType.full_time, True, 11),  # score = 11
        ('79123456789', 41, 50_000, EmploymentType.full_time, True, 10),  # score = 10
        ('79123456789', 18, 10_000, EmploymentType.full_time, True, 7),  # score = 7
        ('79123456789', 18, 10_001, EmploymentType.full_time, True, 7),  # score = 7
        ('79123456789', 18, 29_999, EmploymentType.full_time, True, 7),  # score = 7
        ('79123456789', 18, 30_000, EmploymentType.full_time, True, 8),  # score = 8
        ('79123456788', 18, 30_001, EmploymentType.full_time, True, 8),  # score = 8
        ('79123456789', 18, 49_999, EmploymentType.full_time, True, 8),  # score = 8
        ('79123456789', 18, 50_000, EmploymentType.full_time, True, 9),  # noqa: PT014 score = 9
        ('79123456789', 18, 50_001, EmploymentType.full_time, True, 9),  # score = 9
        ('79123456788', 18, 31_000, EmploymentType.freelance, True, 6),  # score = 6
        ('79123456788', 18, 50_000, EmploymentType.full_time, False, 7), # score = 7
    ]

)
def test_score_profile(
    phone,
    age,
    monthly_income,
    employment_type,
    has_property,
    score
    ):
    user = User(
        phone=phone,
        age=age,
        monthly_income=monthly_income,
        employment_type=employment_type,
        has_property=has_property
    )
    result = score_profile(user)
    assert result == score

@pytest.mark.parametrize(
        ('product_name', 'amount', 'issue_date', 'term_days', 'status', 'close_date', 'score'),
        [
            ('LoyaltyLoan', 49_999_00, date(2024, 10, 10), 30, 'closed', date(2025, 10, 10), 4),
            ('LoyaltyLoan', 50_000_00, date(2025, 10, 10), 30, 'closed', date(2025, 10, 10), 2),
            ('LoyaltyLoan', 50_001_00, date(2025, 10, 10), 30, 'closed', date(2025, 10, 10), 2),
            ('LoyaltyLoan', 99_999_00, date(2025, 10, 10), 30, 'closed', date(2025, 10, 10), 2),
            ('LoyaltyLoan', 100_000_00, date(2025, 10, 10), 30, 'closed', date(2025, 10, 10), 3),
            ('LoyaltyLoan', 100_001_00, date(2025, 10, 10), 30, 'closed', date(2025, 10, 10), 3),
        ]
)
def test_score_history(    
    product_name, 
    amount,
    issue_date,
    term_days,
    status,
    close_date,
    score
    ):
    load_records = [
        LoanRecord(
        product_name = product_name,
        amount = amount,
        issue_date = issue_date,
        term_days = term_days,
        status = status,
        close_date = close_date,
        )
    ]

    result = score_history(load_records)
    
    assert result == score

@pytest.mark.parametrize(
    ('flow_type', 'score', 'expected_name'),
    [
        ('pioneer', 5, 'MicroLoan'),
        ('pioneer', 6, 'MicroLoan'),
        ('pioneer', 7, 'QuickMoney'),
        ('pioneer', 8, 'QuickMoney'),
        ('pioneer', 9, 'ConsumerLoan'),
        ('pioneer', 10, 'ConsumerLoan'),
        ('repeater', 6, 'LoyaltyLoan'),
        ('repeater', 7, 'LoyaltyLoan'),
        ('repeater', 8, 'AdvantagePlus'),
        ('repeater', 9, 'AdvantagePlus'),
        ('repeater', 10, 'PrimeCredit'),
        ('repeater', 11, 'PrimeCredit')
    ]
)
def test_select_product_by_score_valid(flow_type, products_list, score, expected_name):
    product = select_product_by_score(flow_type, score, products_list)
    
    assert product is not None
    assert product.name == expected_name

@pytest.mark.parametrize(
    ('flow_type', 'score'),
    [
        ('pioneer', 4),
        ('pioneer', -4),
        ('repeater', 5),
        ('repeater', -5)
    ]
)
def test_select_product_by_score_invalid(flow_type, score, products_list):
    product = select_product_by_score(flow_type, score, products_list)
    
    assert product is None

def test_select_product_by_score_no_products():
    assert select_product_by_score('repeater', 6, []) is None
    assert select_product_by_score('pioneer', 5, []) is None
