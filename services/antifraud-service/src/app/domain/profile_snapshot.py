from datetime import date

from common.types.enums import EmploymentType
from pydantic import BaseModel


class ProfileSnapshot(BaseModel):
    """
    Снимок профиля пользователя на момент выдачи конкретного займа.

    Содержит замороженные значения профиля,
    использовавшиеся для принятия решения при оформлении займа.
    """

    id: int
    profile_id: int
    loan_id: str
    age: int
    monthly_income: int
    employment_type: EmploymentType
    has_property: bool
    snapshot_date: date
