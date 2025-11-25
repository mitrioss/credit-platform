from datetime import date
from decimal import Decimal

from common.types.enums import ProductNameType, StatusType
from pydantic import BaseModel


class LoanEntry(BaseModel):
    """Запись о займе пользователя."""

    loan_id: str
    product_name: ProductNameType
    amount: int
    issue_date: date
    term_days: int
    interest_rate_daily: Decimal
    overdue: bool
    status: StatusType
    close_date: date | None
