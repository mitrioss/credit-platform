from typing import Protocol

from common.schemas.product import Product
from common.schemas.user import User


class RepositoryProtocol(Protocol):
    def get_pioneer_products(self) -> list[Product]: ...

    def get_repeater_products(self) -> list[Product]: ...

    async def get_user_by_phone(self, phone: str) -> User | None: ...
