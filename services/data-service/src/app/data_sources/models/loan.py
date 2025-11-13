import os
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from common.types.enums import ProductNameType, StatusType
from sqlalchemy import Date, Enum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.data_sources.models.base import Base

if TYPE_CHECKING:
    from app.data_sources.models.profile import Profile

USERNAME: str = os.getenv('USERNAME', '').strip()


class LoanEntry(Base):
    """Займ пользователя"""

    __tablename__ = f'{USERNAME}_loan_entries' if USERNAME else 'loan_entries'
    id: Mapped[int] = mapped_column(primary_key=True)
    loan_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    product_name: Mapped[ProductNameType] = mapped_column(
        Enum(
            ProductNameType,
            name=f'{USERNAME}_product_name_type' if USERNAME else 'product_name_type'
        ),
        nullable=False
    )
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    issue_date: Mapped[date] = mapped_column(Date, nullable=False)
    term_days: Mapped[int] = mapped_column(Integer, nullable=False)
    interest_rate_daily: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    status: Mapped[StatusType] = mapped_column(
        Enum(
            StatusType,
            name=f'{USERNAME}_status_type' if USERNAME else 'status_type'
        ),
        nullable=False
    )
    close_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    profile_id: Mapped[int] = mapped_column(
        ForeignKey(
            f'{USERNAME}_profiles.id' if USERNAME else 'profiles.id',
            ondelete='CASCADE'),
        nullable=False
    )
    profile: Mapped['Profile'] = relationship(back_populates='history')
