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
