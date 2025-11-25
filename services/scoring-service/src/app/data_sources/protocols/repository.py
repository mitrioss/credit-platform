from typing import Protocol

from app.domain.repeater import RepeaterData


class DataRepositoryProtocol(Protocol):
    async def get_user_data(self, phone: str) -> RepeaterData | None: ...
