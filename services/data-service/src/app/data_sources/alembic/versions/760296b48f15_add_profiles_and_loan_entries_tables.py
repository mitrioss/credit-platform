"""add profiles and loan_entries tables

Revision ID: 760296b48f15
Revises:
Create Date: 2025-10-28 14:28:48.751352

"""
import os
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = '760296b48f15'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

USERNAME = os.getenv('USERNAME', '').strip()

def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        f'{USERNAME}_profiles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('phone', sa.String(length=11), nullable=False),
        sa.Column('age', sa.Integer(), nullable=False),
        sa.Column('monthly_income', sa.Integer(), nullable=False),
        sa.Column(
            'employment_type',
            sa.Enum(
                'freelance',
                'full_time', 'jobless',
                name=f'{USERNAME}_EmploymentType'
            ),
            nullable=False
        ),
        sa.Column('has_property', sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('phone')
    )
    op.create_table(
        f'{USERNAME}_loan_entries',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('loan_id', sa.String(length=50), nullable=False),
    sa.Column(
        'product_name',
        sa.Enum(
            'MicroLoan',
            'QuickMoney',
            'ConsumerLoan',
            'LoyaltyLoan',
            'AdvantagePlus',
            'PrimeCredit',
            name=f'{USERNAME}_product_name_type'
        ),
        nullable=False
    ),
    sa.Column('amount', sa.Integer(), nullable=False),
    sa.Column('issue_date', sa.Date(), nullable=False),
    sa.Column('term_days', sa.Integer(), nullable=False),
    sa.Column('interest_rate_daily', sa.Numeric(precision=5, scale=2), nullable=False),
    sa.Column(
        'status',
        sa.Enum(
            'open',
            'closed',
            name=f'{USERNAME}_status_type'
        ),
        nullable=False
    ),
    sa.Column('close_date', sa.Date(), nullable=True),
    sa.Column('profile_id', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(
        ['profile_id'],
        [f'{USERNAME}_profiles.id'],
        ondelete='CASCADE'
    ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('loan_id')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table(f'{USERNAME}_loan_entries')
    op.drop_table(f'{USERNAME}_profiles')
