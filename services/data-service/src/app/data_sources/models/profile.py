import os
from typing import TYPE_CHECKING

from common.types.enums import EmploymentType
from sqlalchemy import Boolean, Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.data_sources.models.base import Base

if TYPE_CHECKING:
    from app.data_sources.models.loan import LoanEntry

USERNAME: str = os.getenv('USERNAME', '').strip()


class Profile(Base):
    """Профиль пользователя"""

    __tablename__ = f'{USERNAME}_profiles' if USERNAME else 'profiles'
    id: Mapped[int] = mapped_column(primary_key=True)
    phone: Mapped[str] = mapped_column(String(11), unique=True, nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    monthly_income: Mapped[int] = mapped_column(Integer, nullable=False)
    employment_type: Mapped[EmploymentType] = mapped_column(
        Enum(
            EmploymentType,
            name=f'{USERNAME}_EmploymentType' if USERNAME else 'EmploymentType'
        ),
        nullable=False
    )
    has_property: Mapped[bool] = mapped_column(Boolean, nullable=False)

    history: Mapped[list['LoanEntry']] = relationship(
        back_populates='profile',
        cascade='all, delete-orphan'
    )
