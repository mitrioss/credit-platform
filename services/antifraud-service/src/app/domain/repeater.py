from typing import NamedTuple

from common.schemas.profile import Profile

from app.domain.loan import LoanEntry
from app.domain.profile_snapshot import ProfileSnapshot


class RepeaterData(NamedTuple):
    """Контейнер для данных repeater."""

    profile: Profile
    history: list[LoanEntry]
    snapshot: ProfileSnapshot
