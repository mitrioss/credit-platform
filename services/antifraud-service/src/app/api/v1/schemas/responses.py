from typing import Annotated

from common.types.enums import AntifraudDecisionType
from pydantic import BaseModel, Field


class DecisionResponse(BaseModel):
    """Ответ антифрод-проверки с итоговым решением и списком причин.

    Атрибуты:
        decision: Итоговое решение по клиенту.
        reasons: Причины отклонения или пустой список при успешном прохождении.
    """

    decision: Annotated[
        AntifraudDecisionType,
        Field(
            description='Решение по проверке клиента',
            examples=[AntifraudDecisionType.passed, AntifraudDecisionType.rejected],
        ),
    ]
    reasons: Annotated[
        list[str],
        Field(
            description='Список причин отказа или пустой список при passed',
            examples=[
                [],
                [
                    'Monthly income is below minimum threshold (min: 200000 RUB)',
                    'There is at least one overdue loan in credit history',
                ],
            ],
        ),
    ]
