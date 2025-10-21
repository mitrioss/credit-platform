from dataclasses import dataclass
from datetime import date
from typing import Literal


@dataclass
class LoanRecord:
    product_name: str
    amount: int
    issue_date: date
    term_days: int
    status: Literal['open', 'closed']
    close_date: date | None = None
