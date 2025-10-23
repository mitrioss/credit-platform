from dataclasses import dataclass
from datetime import date

from common.types.enums import StatusType


@dataclass
class LoanRecord:
    product_name: str
    amount: int
    issue_date: date
    term_days: int
    status: StatusType
    close_date: date | None

    def __post_init__(self) -> None:
        """Преобразует строки в даты, если нужно."""
        if isinstance(self.issue_date, str):  # type: ignore[unreachable]
            self.issue_date = date.fromisoformat(self.issue_date)  # type: ignore[unreachable]
        if isinstance(self.close_date, str):
            self.close_date = date.fromisoformat(self.close_date)  # type: ignore[unreachable]
