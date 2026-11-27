"""supply link district

Revision ID: 9d4e2a7b6c10
Revises: 7c2d9e4f1a35
Create Date: 2026-11-27 10:40:00

"""
from alembic import op
import sqlalchemy as sa


revision = '9d4e2a7b6c10'
down_revision = '7c2d9e4f1a35'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('supply_links', schema=None) as batch_op:
        batch_op.add_column(sa.Column('district', sa.String(length=80), nullable=True))


def downgrade():
    with op.batch_alter_table('supply_links', schema=None) as batch_op:
        batch_op.drop_column('district')
