from enum import Enum
from typing import Annotated

from common.schemas.product import Product
from pydantic import BaseModel, Field


class DecisionType(str, Enum):
    accepted = 'accepted'
    rejected = 'rejected'


class DecisionResponse(BaseModel):
    decision: Annotated[
        DecisionType,
        Field(
            description='Решение по кредитной заявке',
            examples=[DecisionType.accepted, DecisionType.rejected],
        ),
    ]
    product: Product | None = None
