import pytest
from common.schemas.user import User
from common.types.enums import EmploymentType

from app.services.checkers.constants import ReasonMessage


async def test_check_passes_when_all_rules_success(pioneer_checker, attempts_service):
    attempts_service.get_attempts_count.return_value = 1
    user = User(
        phone='79990000001',
        age=30,
        monthly_income=150_000,
        employment_type=EmploymentType.full_time,
        has_property=False,
    )

    reasons = await pioneer_checker.check(user)

    attempts_service.get_attempts_count.assert_awaited_once_with(user.phone)
    assert reasons == []


async def test_check_rejects_when_attempts_limit_exceeded(
    pioneer_checker, attempts_service, pioneer_rules
):
    attempts_service.get_attempts_count.return_value = 4
    user = User(
        phone='79990000002',
        age=30,
        monthly_income=150_000,
        employment_type=EmploymentType.full_time,
        has_property=False,
    )

    reasons = await pioneer_checker.check(user)

    assert reasons == [
        ReasonMessage.ATTEMPTS_LIMIT.format(
            attempts=4,
            window_hours=pioneer_rules.attempts_window_hours,
            max_attempts=pioneer_rules.max_attempts_window_hours,
        )
    ]


async def test_check_flags_low_income_with_property(pioneer_checker, attempts_service):
    attempts_service.get_attempts_count.return_value = 0
    user = User(
        phone='79990000003',
        age=30,
        monthly_income=10_000,
        employment_type=EmploymentType.full_time,
        has_property=True,
    )

    reasons = await pioneer_checker.check(user)

    assert ReasonMessage.PROPERTY_LOW_INCOME.format(min_income=30_000) in reasons

@pytest.mark.parametrize(
    ('phone', 'age', 'monthly_income', 'employment_type', 'has_property', 'expected'),
    [
        pytest.param('79123456789', 17, 50_000, EmploymentType.full_time, False,
                     ReasonMessage.MIN_AGE.format(min_age=18), id='min_age_-1'),
        pytest.param('79123456789', 18, 50_000, EmploymentType.full_time, False, [], id='min_age'),
        pytest.param('79123456789', 19, 50_000, EmploymentType.full_time, False, [], id='min_age_+1'),
        pytest.param('79123456789', 26, 9_999, EmploymentType.full_time, False,
                     ReasonMessage.MIN_INCOME.format(min_income=10_000), id='min_income_-1'),
        pytest.param('79123456789', 26, 10_000, EmploymentType.full_time, False, [], id='min_income'),
        pytest.param('79123456789', 26, 10_001, EmploymentType.full_time, False, [], id='min_income_+1'),
        pytest.param('79123456789', 26, 50_000, EmploymentType.unemployed, True,
                     ReasonMessage.DISALLOWED_EMPLOYMENT.format(
                         emp=EmploymentType.unemployed
                     ),
                     id='min_age_min_income'),
    ]
)
async def test_check_common_rules(
    phone,
    age,
    monthly_income,
    employment_type,
    has_property,
    expected,
    pioneer_checker,
    attempts_service,
):
    attempts_service.get_attempts_count.return_value = 0
    user = User(
        phone=phone,
        age=age,
        monthly_income=monthly_income,
        employment_type=employment_type,
        has_property=has_property,
    )

    reasons = await pioneer_checker.check(user)

    if expected:
        assert expected in reasons
    else:
        assert reasons == []

