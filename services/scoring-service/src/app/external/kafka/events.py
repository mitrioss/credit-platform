from datetime import UTC, datetime
from typing import Any

from common.schemas.product import Product
from common.schemas.user import User


class EventFactory:
    """Фабрика событий Kafka для скоринг-сервиса."""

    VERSION = 1

    @staticmethod
    def _generate_loan_id(phone: str) -> str:
        """Создаёт уникальный loan_id в формате loan_{phone}_{timestamp}."""

        timestamp = datetime.now(UTC).strftime('%Y%m%d%H%M%S')
        return f'loan_{phone}_{timestamp}'

    @staticmethod
    def _generate_occurred_at() -> str:
        """Текущее время в формате ISO 8601 с миллисекундами и Z."""

        return (
            datetime.now(UTC)
            .isoformat(timespec='milliseconds')
            .replace('+00:00', 'Z')
        )

    @classmethod
    def pioneer_accepted(cls, user: User, product: Product) -> dict[str, Any]:
        """Формирует событие PIONEER_ACCEPTED."""

        loan_id = cls._generate_loan_id(user.phone)
        occurred_at = cls._generate_occurred_at()
        issue_date = datetime.now(UTC).date()

        return {
            'version': cls.VERSION,
            'occurred_at': occurred_at,
            'phone': user.phone,
            'event': 'pioneer_accepted',
            'profile': {
                'age': user.age,
                'monthly_income': user.monthly_income,
                'employment_type': user.employment_type,
                'has_property': user.has_property,
            },
            'history_entry': {
                'loan_id': loan_id,
                'product_name': product.name,
                'amount': product.max_amount,
                'issue_date': issue_date,
                'term_days': product.term_days,
                'interest_rate_daily':product.interest_rate_daily,
                'status': 'open',
                'close_date': None,
            },
        }

    @classmethod
    def repeater_accepted(cls, phone: str, product: Product) -> dict[str, Any]:
        """Формирует событие REPEATER_ACCEPTED."""

        loan_id = cls._generate_loan_id(phone)
        occurred_at = cls._generate_occurred_at()
        issue_date = datetime.now(UTC).date()

        return {
            'version': cls.VERSION,
            'occurred_at': occurred_at,
            'phone': phone,
            'event': 'repeater_accepted',
            'profile': None,
            'history_entry': {
                'loan_id': loan_id,
                'product_name': product.name,
                'amount': product.max_amount,
                'issue_date': issue_date,
                'term_days': product.term_days,
                'interest_rate_daily':product.interest_rate_daily,
                'status': 'open',
                'close_date': None,
            },
        }
