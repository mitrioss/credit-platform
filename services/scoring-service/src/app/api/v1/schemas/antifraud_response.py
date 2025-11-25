from common.types.enums import AntifraudDecisionType
from pydantic import BaseModel


class AntifraudResponse(BaseModel):
    decision: AntifraudDecisionType
    reasons: list[str]
