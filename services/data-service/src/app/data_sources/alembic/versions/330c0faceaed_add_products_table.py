"""add products table

Revision ID: 330c0faceaed
Revises: 760296b48f15
Create Date: 2025-10-31 13:20:14.440376

"""
import os
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = '330c0faceaed'
down_revision: str | Sequence[str] | None = '760296b48f15'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

USERNAME = os.getenv('USERNAME', '').strip()
def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        f'{USERNAME}_products',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column(
        'flow_type',
        sa.Enum('repeater',
                'pioneer',
                name=f'{USERNAME}_flow_type'
        ),
        nullable=False
    ),

    sa.Column(
        'name',
        sa.Enum(
            'MicroLoan',
            'QuickMoney',
            'ConsumerLoan',
            'LoyaltyLoan',
            'AdvantagePlus',
            'PrimeCredit',
            name=f'{USERNAME}_product_name_type',
            create_type=False
        ),
        nullable=False
    ),
    sa.Column('max_amount', sa.Integer(), nullable=False),
    sa.Column('term_days', sa.Integer(), nullable=False),
    sa.Column('interest_rate_daily', sa.Numeric(precision=5, scale=2), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table(f'{USERNAME}_products')
