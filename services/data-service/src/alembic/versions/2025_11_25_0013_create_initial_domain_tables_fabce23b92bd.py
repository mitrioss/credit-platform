"""create initial domain tables

Revision ID: fabce23b92bd
Revises: 1
Create Date: 2025-11-25 00:13:22.124836

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = 'fabce23b92bd'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('products',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column(
        'flow_type',
        sa.Enum(
            'repeater',
            'pioneer',
            name='flow_type',
            native_enum=False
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
            name='product_name_type',
            native_enum=False
        ),
        nullable=False
    ),
    sa.Column('max_amount', sa.Integer(), nullable=False),
    sa.Column('term_days', sa.Integer(), nullable=False),
    sa.Column('interest_rate_daily', sa.Numeric(precision=5, scale=2), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name')
    )
    op.create_table('profiles',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('phone', sa.String(length=11), nullable=False),
    sa.Column('age', sa.Integer(), nullable=False),
    sa.Column('monthly_income', sa.Integer(), nullable=False),
    sa.Column(
        'employment_type',
        sa.Enum(
            'freelance',
            'full_time',
            'unemployed',
            name='EmploymentType',
            native_enum=False
        ),
        nullable=False
    ),
    sa.Column('has_property', sa.Boolean(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('phone')
    )
    op.create_table('loan_entries',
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
            name='product_name_type',
            native_enum=False
        ),
        nullable=False
    ),
    sa.Column('amount', sa.Integer(), nullable=False),
    sa.Column('issue_date', sa.Date(), nullable=False),
    sa.Column('term_days', sa.Integer(), nullable=False),
    sa.Column('interest_rate_daily', sa.Numeric(precision=5, scale=2), nullable=False),
    sa.Column('overdue', sa.Boolean(), nullable=False),
    sa.Column(
        'status',
        sa.Enum(
            'open',
            'closed',
            name='status_type',
            native_enum=False
        ),
        nullable=False
    ),
    sa.Column('close_date', sa.Date(), nullable=True),
    sa.Column('profile_id', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['profile_id'], ['profiles.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('loan_id')
    )
    op.create_table('profile_snapshots',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('profile_id', sa.Integer(), nullable=False),
    sa.Column('loan_id', sa.String(), nullable=False),
    sa.Column('age', sa.Integer(), nullable=False),
    sa.Column('monthly_income', sa.Integer(), nullable=False),
    sa.Column(
        'employment_type',
        sa.Enum(
            'freelance',
            'full_time',
            'unemployed',
            name='employment_type_snapshot',
            native_enum=False
        ),
        nullable=False
    ),
    sa.Column('has_property', sa.Boolean(), nullable=False),
    sa.Column('snapshot_date', sa.Date(), nullable=False),
    sa.ForeignKeyConstraint(['loan_id'], ['loan_entries.loan_id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['profile_id'], ['profiles.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('loan_id')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('profile_snapshots')
    op.drop_table('loan_entries')
    op.drop_table('profiles')
    op.drop_table('products')
