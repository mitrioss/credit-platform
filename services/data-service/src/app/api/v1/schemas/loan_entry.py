from datetime import date
from typing import Annotated

from common.types.enums import ProductNameType, StatusType
from pydantic import BaseModel, Field, model_validator


class LoanEntry(BaseModel):
    loan_id: Annotated[
        str,
        Field(
            description='Уникальный идентификатор займа',
            json_schema_extra={'examples': ['loan_20251020_001']},
        ),
    ]
    product_name: Annotated[
        ProductNameType,
        Field(
            description='Название займа',
            json_schema_extra={'examples': ['MicroLoan', 'PrimeCredit']},
        ),
    ]
    amount: Annotated[
        int,
        Field(
            gt=0,
            description='Сумма займа в копейках',
            json_schema_extra={'examples': [30_000_00, 150_000_00]},
        ),
    ]
    issue_date: Annotated[
        date,
        Field(
            description='Дата выдачи займа',
        ),
    ]
    term_days: Annotated[
        int,
        Field(
            gt=0,
            description='Количество дней на выплату займа',
        ),
    ]
    status: Annotated[
        StatusType,
        Field(
            description='Статус займа',
        ),
    ]
    close_date: Annotated[
        date | None,
        Field(
            description='Дата закрытия займа',
            json_schema_extra={'examples': [None, '2025-04-15']},
        ),
    ]

    @model_validator(mode='after')
    def validate_close_date(self) -> 'LoanEntry':
        """Проверяет, что close_date корректно соотнесён со статусом"""
        if self.status == 'open' and self.close_date is not None:
            raise ValueError("close_date должно быть null, если статус = 'open'")
        if self.status != 'open' and self.close_date is None:
            raise ValueError("close_date не может быть null, если статус != 'open'")
        return self

class LoanEntryUpdate(BaseModel):
    loan_id: Annotated[
        str,
        Field(
            description='Уникальный идентификатор займа',
            json_schema_extra={'examples': ['loan_YYYYMMDD_NNN', 'loan_19991231_001']},
        ),
    ]
    status: Annotated[
        StatusType | None,
        Field(
            default=None,
            description='Новый статус займа',
            json_schema_extra={'examples': ['open', 'closed']},
        ),
    ]
    close_date: Annotated[
        date | None,
        Field(
            default=None,
            description='Дата закрытия займа',
            json_schema_extra={'examples': [None, '2025-04-15']},
        ),
    ]

    @model_validator(mode='after')
    def validate_close_date(self) -> 'LoanEntryUpdate':
        """Проверяет, что close_date корректно соотнесён со статусом"""
        if self.status == 'open' and self.close_date is not None:
            raise ValueError("close_date должно быть null, если статус = 'open'")
        if self.status != 'open' and self.close_date is None:
            raise ValueError("close_date не может быть null, если статус != 'open'")
        return self
