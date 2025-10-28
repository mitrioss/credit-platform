from collections.abc import Iterable
from decimal import Decimal

from common.schemas.product import Product
from common.types.enums import ProductNameType

PIONEER_DEFAULT_PRODUCTS = [
    Product(
        name=ProductNameType.ConsumerLoan,
        max_amount=500000,
        term_days=365,
        interest_rate_daily=Decimal('1.5'),
    ),
    Product(
        name=ProductNameType.QuickMoney,
        max_amount=200000,
        term_days=180,
        interest_rate_daily=Decimal('2.0'),
    ),
    Product(
        name=ProductNameType.MicroLoan,
        max_amount=100000,
        term_days=90,
        interest_rate_daily=Decimal('4.3'),
    ),
]

REPEATER_DEFAULT_PRODUCTS = [
    Product(
        name=ProductNameType.PrimeCredit,
        max_amount=500000,
        term_days=365,
        interest_rate_daily=Decimal('1.5'),
    ),
    Product(
        name=ProductNameType.AdvantagePlus,
        max_amount=200000,
        term_days=180,
        interest_rate_daily=Decimal('2.0'),
    ),
    Product(
        name=ProductNameType.LoyaltyLoan,
        max_amount=100000,
        term_days=90,
        interest_rate_daily=Decimal('4.3'),
    ),
]


class ProductRepository:
    def __init__(
        self,
        pioneer_products: Iterable[Product] | None = None,
        repeater_products: Iterable[Product] | None = None,
    ) -> None:
        self.known_phones: set[str] = set()
        self.pioneer_products = list(pioneer_products) if pioneer_products else []
        self.repeater_products = list(repeater_products) if repeater_products else []

    def get_pioneer_products(self) -> list[Product]:
        return self.pioneer_products

    def get_repeater_products(self) -> list[Product]:
        return self.repeater_products

    def get_user_by_phone(self, phone: str) -> bool:
        return phone in self.known_phones

    def add_user(self, user: str) -> None:
        self.known_phones.add(user)
