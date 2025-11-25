from pathlib import Path

import yaml
from pydantic import BaseModel


class RangePoints(BaseModel):
    min: int | None = None
    max: int | None = None
    points: int


class ProductRule(BaseModel):
    min_score: int
    product: str | None = None


class CommonRules(BaseModel):
    age: list[RangePoints]
    income: list[RangePoints]
    employment: dict[str, int]
    property: int
    min_score: int

    product_mapping: list[ProductRule]

class PioneerRules(CommonRules):
    pass


class RepeaterRules(CommonRules):
    history_age_points: int
    last_loan_amount: list[RangePoints]


class RulesConfig(BaseModel):
    pioneer: PioneerRules
    repeater: RepeaterRules

    @classmethod
    def load(cls, base_path: Path) -> 'RulesConfig':
        return cls(
            pioneer=yaml.safe_load((base_path / 'pioneer.yaml').read_text()),
            repeater=yaml.safe_load((base_path / 'repeater.yaml').read_text()),
        )
