"""mahalla office phone and address

Revision ID: b3f1c8d2e4a7
Revises: 9d4e2a7b6c10
Create Date: 2026-11-29 17:10:00

"""
from alembic import op
import sqlalchemy as sa


revision = 'b3f1c8d2e4a7'
down_revision = '9d4e2a7b6c10'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('mahallas', schema=None) as batch_op:
        batch_op.add_column(sa.Column('phone', sa.String(length=20), nullable=True))
        batch_op.add_column(sa.Column('address', sa.String(length=200), nullable=True))


def downgrade():
    with op.batch_alter_table('mahallas', schema=None) as batch_op:
        batch_op.drop_column('address')
        batch_op.drop_column('phone')
