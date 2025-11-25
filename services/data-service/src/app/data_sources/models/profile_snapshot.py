from datetime import date
from typing import TYPE_CHECKING

from common.types.enums import EmploymentType
from sqlalchemy import (
    Boolean,
    Date,
    Enum,
    ForeignKey,
    Integer,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.data_sources.models.base import Base

if TYPE_CHECKING:
    from app.data_sources.models.loan import LoanEntry
    from app.data_sources.models.profile import Profile


class ProfileSnapshot(Base):
    """
    Снимок профиля пользователя на момент выдачи конкретного займа.
    Хранит замороженные значения профиля,
    использовавшиеся для принятия решения.
    """

    __tablename__ = 'profile_snapshots'

    id: Mapped[int] = mapped_column(primary_key=True)

    profile_id: Mapped[int] = mapped_column(
        ForeignKey('profiles.id', ondelete='CASCADE'),
        nullable=False
    )
    loan_id: Mapped[str] = mapped_column(
        ForeignKey('loan_entries.loan_id', ondelete='CASCADE'),
        unique=True,
        nullable=False
    )

    profile: Mapped['Profile'] = relationship()
    loan_entry: Mapped['LoanEntry'] = relationship(back_populates='profile_snapshot')

    age: Mapped[int] = mapped_column(Integer, nullable=False)
    monthly_income: Mapped[int] = mapped_column(Integer, nullable=False)
    employment_type: Mapped[EmploymentType] = mapped_column(
        Enum(
            EmploymentType,
            name='employment_type_snapshot',
            native_enum=False,
        ),
        nullable=False
    )
    has_property: Mapped[bool] = mapped_column(Boolean, nullable=False)

    snapshot_date: Mapped[date] = mapped_column(Date, nullable=False)
