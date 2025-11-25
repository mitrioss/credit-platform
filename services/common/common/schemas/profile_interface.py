from typing import Protocol
from common.types.enums import EmploymentType


class ProfileInterface(Protocol):
    age: int
    monthly_income: int
    employment_type: EmploymentType
    has_property: bool