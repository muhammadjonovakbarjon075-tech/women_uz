"""academy: step-by-step text of each lesson video ("Videoni o'qing")

Revision ID: a3d6f9b2c4e7
Revises: f2c8a4e6b1d3
Create Date: 2026-12-25 18:30:00

"""
from alembic import op
import sqlalchemy as sa


revision = 'a3d6f9b2c4e7'
down_revision = 'f2c8a4e6b1d3'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('lessons') as batch:
        batch.add_column(sa.Column('video_text', sa.Text(), nullable=True))
        batch.add_column(sa.Column('video_text_status', sa.String(length=10), server_default='none', nullable=False))
        batch.add_column(sa.Column('video_text_video', sa.String(length=11), nullable=True))
        batch.add_column(sa.Column('video_text_reports', sa.Integer(), server_default='0', nullable=False))


def downgrade():
    with op.batch_alter_table('lessons') as batch:
        batch.drop_column('video_text_reports')
        batch.drop_column('video_text_video')
        batch.drop_column('video_text_status')
        batch.drop_column('video_text')
