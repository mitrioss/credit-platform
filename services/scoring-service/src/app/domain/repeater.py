from typing import NamedTuple

from common.schemas.loan import LoanEntry
from common.schemas.profile import Profile


class RepeaterData(NamedTuple):
    """Контейнер для данных repeater."""

    profile: Profile
    history: list[LoanEntry]
