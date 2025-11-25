from decimal import Decimal
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator


class CommonRules(BaseModel):
    min_age: int = Field(..., alias='min_age')
    min_monthly_income: int = Field(..., alias='min_monthly_income')
    disallowed_employment_types: list[str] = Field(
        ..., alias='disallowed_employment_types'
    )

    @field_validator('min_age', 'min_monthly_income')
    @classmethod
    def _positive_int(cls, value: int) -> int:
        if value <= 0:
            raise ValueError('value must be greater than 0')
        return value

    @field_validator('disallowed_employment_types')
    @classmethod
    def _non_empty_employment_list(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError('disallowed_employment_types must not be empty')
        return value


class EmploymentDowngrade(BaseModel):
    from_: str = Field(..., alias='from')
    to: list[str] = Field(..., alias='to')

    @field_validator('to')
    @classmethod
    def _non_empty_to(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError('employment downgrade "to" list must not be empty')
        return value


class PioneerRules(CommonRules):
    attempts_window_hours: int = Field(..., alias='attempts_window_hours')
    max_attempts_window_hours: int = Field(..., alias='max_attempts_window_hours')
    min_income_with_property: int = Field(..., alias='min_income_with_property')

    @field_validator(
        'attempts_window_hours',
        'max_attempts_window_hours',
        'min_income_with_property',
    )
    @classmethod
    def _positive_fields(cls, value: int) -> int:
        if value <= 0:
            raise ValueError('value must be greater than 0')
        return value


class RepeaterRules(CommonRules):
    open_status_max_days: int = Field(..., alias='open_status_max_days')
    income_increase_threshold: Decimal = Field(..., alias='income_increase_threshold')
    income_decrease_threshold: Decimal = Field(..., alias='income_decrease_threshold')
    allowed_profile_change_days: int = Field(..., alias='allowed_profile_change_days')
    employment_downgrade: EmploymentDowngrade = Field(
        ..., alias='employment_downgrade'
    )

    @field_validator('open_status_max_days', 'allowed_profile_change_days')
    @classmethod
    def _positive_days(cls, value: int) -> int:
        if value <= 0:
            raise ValueError('value must be greater than 0')
        return value

    @field_validator('income_increase_threshold')
    @classmethod
    def _validate_income_increase_threshold(cls, value: Decimal) -> Decimal:
        if value < 1:
            raise ValueError('income_increase_threshold must be >= 1')
        return value

    @field_validator('income_decrease_threshold')
    @classmethod
    def _validate_income_decrease_threshold(cls, value: Decimal) -> Decimal:
        if value <= 0 or value > 1:
            raise ValueError('income_decrease_threshold must be in (0, 1]')
        return value


class RulesConfig(BaseModel):
    pioneer: PioneerRules
    repeater: RepeaterRules

    @classmethod
    def load(cls, base_path: Path) -> 'RulesConfig':
        return cls(
            pioneer=yaml.safe_load((base_path / 'pioneer.yaml').read_text()),
            repeater=yaml.safe_load((base_path / 'repeater.yaml').read_text()),
        )
