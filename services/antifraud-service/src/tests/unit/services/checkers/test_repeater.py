from datetime import UTC, datetime

import pytest
from common.schemas.profile import Profile
from common.types.enums import (
    EmploymentType,
)

from app.domain.repeater import RepeaterData
from app.services.checkers.constants import ReasonMessage


@pytest.mark.parametrize(
    ('age', 'monthly_income', 'employment_type', 'expected'),
    [
        pytest.param(17, 10_000, EmploymentType.full_time,
                     ReasonMessage.MIN_AGE.format(min_age=18), id='min_age_-1'),
        pytest.param(18, 10_000, EmploymentType.full_time, [], id='min_age'),
        pytest.param(19, 10_000, EmploymentType.full_time, [], id='min_age_+1'),
        pytest.param(26, 9_999, EmploymentType.full_time,
                     ReasonMessage.MIN_INCOME.format(
                         min_income=10_000
                     ), id='min_income_-1'),
        pytest.param(26, 10_000, EmploymentType.full_time, [], id='min_income'),
        pytest.param(26, 10_001, EmploymentType.full_time, [], id='min_income_+1'),
        pytest.param(26, 10_000, EmploymentType.unemployed,
                     ReasonMessage.DISALLOWED_EMPLOYMENT.format(
                         emp=EmploymentType.unemployed), id='min_age_min_income'
        ),
    ]
)
async def test_check_common_rules(
    age,
    monthly_income,
    employment_type,
    expected,
    repeater_checker,
    history,
    snapshot_common,
):
    profile = Profile(
        age=age,
        monthly_income=monthly_income,
        employment_type=employment_type,
        has_property=True,
    )

    reasons = await repeater_checker.check(
        RepeaterData(profile=profile, history=history, snapshot=snapshot_common)
    )

    if expected:
        assert expected in reasons
    else:
        assert reasons == []


async def test_overdue_true(repeater_checker, history_with_overdue, snapshot):
    profile = Profile(
        age=30,
        monthly_income=100_000,
        employment_type=EmploymentType.full_time,
        has_property=True,
    )


    reasons = await repeater_checker.check(
        RepeaterData(profile=profile, history=history_with_overdue, snapshot=snapshot)
    )

    assert ReasonMessage.OVERDUE in reasons

async def test_open_long_true(
        repeater_checker, repeater_rules, history_with_open_long, snapshot
):
    profile = Profile(
        age=30,
        monthly_income=100_000,
        employment_type=EmploymentType.full_time,
        has_property=True,
    )


    reasons = await repeater_checker.check(
        RepeaterData(profile=profile, history=history_with_open_long, snapshot=snapshot)
    )

    assert ReasonMessage.OPEN_TOO_LONG.format(
        max_days=repeater_rules.open_status_max_days
    ) in reasons


@pytest.mark.parametrize(
    ('snapshot_income', 'current_income', 'expected'),
    [
        (
            100_000,
            200_000,
            ReasonMessage.INCOME_JUMP.format(percent=100),
        ),
        (
            200_000,
            90_000,
            ReasonMessage.INCOME_DROP.format(percent=55),
        ),
    ],
)
async def test_income_change(
    snapshot_income,
    current_income,
    expected,
    repeater_checker,
    history,
    snapshot,
):
    profile = Profile(
        age=30,
        monthly_income=current_income,
        employment_type=EmploymentType.full_time,
        has_property=True,
    )
    recent_date = datetime.now(UTC).date()
    snapshot_local = snapshot.model_copy(
        update={
            'snapshot_date': recent_date,
            'monthly_income': snapshot_income,
            'employment_type': EmploymentType.full_time,
        }
    )

    reasons = await repeater_checker.check(
        RepeaterData(profile=profile, history=history, snapshot=snapshot_local)
    )

    assert expected in reasons


async def test_employment_change(
    repeater_checker,
    history,
    snapshot,
):
    profile = Profile(
        age=30,
        monthly_income=120_000,
        employment_type=EmploymentType.freelance,
        has_property=True,
    )
    recent_date = datetime.now(UTC).date()
    snapshot_local = snapshot.model_copy(
        update={
            'snapshot_date': recent_date,
            'monthly_income': profile.monthly_income,
            'employment_type': EmploymentType.full_time,
        }
    )

    reasons = await repeater_checker.check(
        RepeaterData(profile=profile, history=history, snapshot=snapshot_local)
    )

    assert ReasonMessage.EMPLOYMENT_CHANGE.format(
        from_=EmploymentType.full_time,
        to=EmploymentType.freelance,
    ) in reasons
