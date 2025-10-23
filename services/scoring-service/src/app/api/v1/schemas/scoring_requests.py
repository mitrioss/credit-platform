"""Pydantic-схемы для входных запросов скоринга."""

from common.schemas.product import Product
from common.schemas.user import PhoneStr, User
from pydantic import BaseModel


class PioneerRequest(BaseModel):
    """Данные для скоринга нового клиента с полным профилем."""

    user_data: User
    products: list[Product]


class RepeaterRequest(BaseModel):
    """Данные для скоринга повторного клиента по номеру телефона."""

    phone: PhoneStr
    products: list[Product]
