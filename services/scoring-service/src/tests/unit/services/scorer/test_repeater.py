from decimal import Decimal

import pytest
from common.schemas.loan import LoanEntry
from common.schemas.product import Product
from common.schemas.profile import Profile
from common.schemas.user import User
from common.types.enums import EmploymentType, ProductNameType

from app.domain.repeater import RepeaterData
from app.services.scorer.history import HistoryScorer
from app.services.scorer.repeater import RepeaterScorer


@pytest.mark.parametrize(
    ('age', 'monthly_income', 'employment_type', 'has_property', 'expected_score'),
    [
        pytest.param(
            18, 10_000, EmploymentType.full_time, True, 7, id='min_age_min_income'
        ),
        pytest.param(
            19, 50_000, EmploymentType.full_time, True, 9, id='age_19_high_income'
        ),
        pytest.param(
            25, 50_000, EmploymentType.full_time, True, 9, id='age_25_high_income'
        ),
        pytest.param(26, 50_000, EmploymentType.full_time, True, 11, id='age_26'),
        pytest.param(27, 50_000, EmploymentType.full_time, True, 11, id='age_27'),
        pytest.param(39, 50_000, EmploymentType.full_time, True, 11, id='age_39'),
        pytest.param(40, 50_000, EmploymentType.full_time, True, 11, id='age_40'),
        pytest.param(41, 50_000, EmploymentType.full_time, True, 10, id='age_41'),
        pytest.param(18, 10_001, EmploymentType.full_time, True, 7, id='income_10001'),
        pytest.param(18, 29_999, EmploymentType.full_time, True, 7, id='income_29999'),
        pytest.param(18, 30_000, EmploymentType.full_time, True, 8, id='income_30000'),
        pytest.param(18, 30_001, EmploymentType.full_time, True, 8, id='income_30001'),
        pytest.param(18, 49_999, EmploymentType.full_time, True, 8, id='income_49999'),
        pytest.param(18, 50_000, EmploymentType.full_time, True, 9, id='income_50000'),
        pytest.param(18, 50_001, EmploymentType.full_time, True, 9, id='income_50001'),
        pytest.param(18, 31_000, EmploymentType.freelance, True, 6, id='freelance'),
        pytest.param(
            18, 50_000, EmploymentType.full_time, False, 7, id='no_property_score_7'
        ),
    ]
)
def test_score_profile(
    mocker,
    age,
    monthly_income,
    employment_type,
    has_property,
    expected_score,
    repeater_rules,
):
    history_scorer = mocker.Mock(spec=HistoryScorer)
    history_scorer.score_history.return_value = 0
    scorer = RepeaterScorer(repeater_rules, history_scorer)
    user = User(
        phone='79123456789',
        age=age,
        monthly_income=monthly_income,
        employment_type=employment_type,
        has_property=has_property
    )

    assert scorer.score_profile(user) == expected_score


def test_score_and_select_product_accepts_with_history(
        mock_history_scorer, repeater_rules
):
    """Клиент с достаточными баллами профиля и истории получает лучший продукт."""
    mock_history_scorer.score_history.return_value = 2
    scorer = RepeaterScorer(repeater_rules, mock_history_scorer)

    profile = Profile(
        age=30,
        monthly_income=60_000,
        employment_type=EmploymentType.full_time,
        has_property=True,
    )
    history: list[LoanEntry] = []
    data = RepeaterData(profile=profile, history=history)
    products = [
        Product(
            name=ProductNameType.LoyaltyLoan,
            max_amount=100_000, term_days=30,
            interest_rate_daily=Decimal('1.0')
        ),
        Product(
            name=ProductNameType.AdvantagePlus,
            max_amount=200_000, term_days=60,
            interest_rate_daily=Decimal('1.5')
        ),
        Product(
            name=ProductNameType.PrimeCredit,
            max_amount=300_000, term_days=90,
            interest_rate_daily=Decimal('2.0')
        ),
    ]

    selected = scorer.score_and_select_product(data, products)

    mock_history_scorer.score_history.assert_called_once_with(history)
    assert selected is not None
    assert selected.name == ProductNameType.PrimeCredit


def test_score_and_select_product_rejects_when_below_threshold(
        mock_history_scorer, repeater_rules
):
    """Низкий суммарный балл ведёт к отказу."""
    mock_history_scorer.score_history.return_value = 0
    scorer = RepeaterScorer(repeater_rules, mock_history_scorer)

    profile = Profile(
        age=18,
        monthly_income=10_000,
        employment_type=EmploymentType.freelance,
        has_property=False,
    )
    history: list[LoanEntry] = []
    data = RepeaterData(profile=profile, history=history)
    products = [
        Product(
            name=ProductNameType.LoyaltyLoan,
            max_amount=100_000,
            term_days=30,
            interest_rate_daily=Decimal('1.0')
        ),
    ]

    assert scorer.score_and_select_product(data, products) is None
    mock_history_scorer.score_history.assert_called_once_with(history)
