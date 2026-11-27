"""craft cover photo uploaded by admin

Revision ID: 7c2d9e4f1a35
Revises: 5b1e7c3a9d20
Create Date: 2026-11-27 10:00:00

"""
from alembic import op
import sqlalchemy as sa


revision = '7c2d9e4f1a35'
down_revision = '5b1e7c3a9d20'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('crafts', schema=None) as batch_op:
        batch_op.add_column(sa.Column('photo_webp', sa.LargeBinary(), nullable=True))
        batch_op.add_column(sa.Column('photo_credit', sa.String(length=200), nullable=True))
        batch_op.add_column(sa.Column('photo_version', sa.Integer(), server_default='0', nullable=False))


def downgrade():
    with op.batch_alter_table('crafts', schema=None) as batch_op:
        batch_op.drop_column('photo_version')
        batch_op.drop_column('photo_credit')
        batch_op.drop_column('photo_webp')
