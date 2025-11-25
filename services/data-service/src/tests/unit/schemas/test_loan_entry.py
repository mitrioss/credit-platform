from datetime import date
from decimal import Decimal

import pytest
from common.schemas.loan import LoanEntry
from common.types.enums import ProductNameType, StatusType
from pydantic import ValidationError


def test_open_loan_entry_valid(test_loan_entry):
    assert test_loan_entry.status == StatusType.open
    assert test_loan_entry.close_date is None


def test_status_open_with_close_date_invalid():
    with pytest.raises(ValidationError) as e:
        LoanEntry(
            loan_id='loan_20251019_002',
            product_name=ProductNameType.MicroLoan,
            amount=50_000_00,
            issue_date=date(2025, 9, 1),
            term_days=15,
            interest_rate_daily = Decimal('14.6'),
            overdue=False,
            status=StatusType.open,
            close_date=date(2025, 9, 16),
        )
    assert "close_date должно быть null, если статус = 'open'" in str(e.value)


def test_status_closed_without_close_date_invalid():
    with pytest.raises(ValidationError) as e:
        LoanEntry(
            loan_id='loan_20251019_003',
            product_name=ProductNameType.MicroLoan,
            amount=75_000_00,
            issue_date=date(2025, 8, 1),
            term_days=10,
            interest_rate_daily = Decimal('14.6'),
            overdue=False,
            status=StatusType.closed,
            close_date=None,
        )
    assert "close_date не может быть null, если статус != 'open'" in str(e.value)


def test_status_closed_with_close_date_valid():
    entry = LoanEntry(
        loan_id='loan_20251019_004',
        product_name=ProductNameType.MicroLoan,
        amount=120_000_00,
        issue_date=date(2025, 7, 1),
        term_days=20,
        interest_rate_daily = Decimal('14.6'),
        overdue=False,
        status=StatusType.closed,
        close_date=date(2025, 7, 21),
    )
    assert entry.status == StatusType.closed
    assert entry.close_date == date(2025, 7, 21)
