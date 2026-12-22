"""studio: saved garments and the public catalog

Revision ID: f2c8a4e6b1d3
Revises: e1b4c7d9a2f5
Create Date: 2026-12-22 18:00:00

"""
from alembic import op
import sqlalchemy as sa


revision = 'f2c8a4e6b1d3'
down_revision = 'e1b4c7d9a2f5'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'saved_garments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('slug', sa.String(length=20), nullable=False),
        sa.Column('title', sa.String(length=60), nullable=False),
        sa.Column('form', sa.JSON(), nullable=False),
        sa.Column('fabric_width', sa.Integer(), nullable=False),
        sa.Column('fabric_cm', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=10), server_default='private', nullable=False),
        sa.Column('note', sa.String(length=200), server_default='', nullable=False),
        sa.Column('photo_webp', sa.LargeBinary(), nullable=True),
        sa.Column('published_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_saved_garments_user_id', 'saved_garments', ['user_id'])
    op.create_index('ix_saved_garments_status', 'saved_garments', ['status'])


def downgrade():
    op.drop_index('ix_saved_garments_status', table_name='saved_garments')
    op.drop_index('ix_saved_garments_user_id', table_name='saved_garments')
    op.drop_table('saved_garments')
