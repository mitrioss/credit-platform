from decimal import Decimal

from common.types.enums import FlowType, ProductNameType
from sqlalchemy import Enum, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.data_sources.models.base import Base


class Product(Base):
    """Кредитные продукты"""

    __tablename__ = 'products'
    id: Mapped[int] = mapped_column(primary_key=True)

    flow_type: Mapped[FlowType] = mapped_column(
        Enum(FlowType, name='flow_type', native_enum=False),
        nullable=False
    )

    name: Mapped[ProductNameType] = mapped_column(
        Enum(
            ProductNameType,
            name='product_name_type',
            native_enum=False,
        ),
        unique=True,
        nullable=False
    )

    max_amount: Mapped[int] = mapped_column(Integer, nullable=False)
    term_days: Mapped[int] = mapped_column(Integer, nullable=False)
    interest_rate_daily: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
