from datetime import date
from decimal import Decimal

import pytest
from common.schemas.loan import LoanEntry
from common.types.enums import ProductNameType, StatusType

from app.services.scorer.history import HistoryScorer


@pytest.mark.parametrize(
    ('amount', 'issue_date', 'close_date', 'expected_score'),
    [
        pytest.param(
            49_999, date(2024, 10, 10), date(2025, 10, 10), 4, id='amount_49_999_and_history_age'
        ),
        pytest.param(
            50_000, date(2025, 10, 10), date(2025, 10, 10), 2, id='amount_50_000'
        ),
        pytest.param(
            50_001, date(2025, 10, 10), date(2025, 10, 10), 2, id='amount_50_001'
        ),
        pytest.param(
            99_999, date(2025, 10, 10), date(2025, 10, 10), 2, id='amount_99_999'
        ),
        pytest.param(
            100_000, date(2025, 10, 10), date(2025, 10, 10), 2, id='amount_100_000'
        ),
        pytest.param(
            100_001, date(2025, 10, 10), date(2025, 10, 10), 3, id='amount_100_001'
        ),
    ]
)
def test_score_history(
    repeater_rules,
    amount,
    issue_date,
    close_date,
    expected_score,
):
    history = [
        LoanEntry(
            loan_id = 'loan_id_1',
            product_name = ProductNameType.LoyaltyLoan,
            amount = amount,
            issue_date = issue_date,
            interest_rate_daily = Decimal('10.0'),
            overdue = False,
            term_days = 30,
            status = StatusType.closed,
            close_date = close_date,
        )
    ]
    scorer = HistoryScorer(repeater_rules)

    assert scorer.score_history(history) == expected_score


def test_score_history_returns_zero_for_empty(repeater_rules):
    scorer = HistoryScorer(repeater_rules)

    assert scorer.score_history([]) == 0
    assert scorer.score_history(None) == 0
