from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field

from common.types.enums import ProductNameType


class Product(BaseModel):
    name: Annotated[
        ProductNameType,
        Field(
            min_length=3,
            max_length=256,
            description='Название кредитного продукта',
            examples=['MicroLoan', 'PrimeCredit'],
        )
    ]

    max_amount: Annotated[
        int,
        Field(
            ge=0,
            description='Максимальная сумма кредита в копейках',
            examples=[500000, 2000000],
        )
    ]

    term_days: Annotated[
        int,
        Field(
            ge=1,
            le=3650,
            description='Срок кредита в днях',
            examples=[365, 1800],
        )
    ]

    interest_rate_daily: Annotated[
        Decimal,
        Field(
            ge=Decimal('0.01'),
            le=Decimal('100'),
            description='Процентная ставка в день, %',
            examples=[Decimal('0.5'), Decimal('2.0')]
        )
    ]
