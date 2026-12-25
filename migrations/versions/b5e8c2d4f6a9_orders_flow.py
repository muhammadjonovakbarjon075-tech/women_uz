"""orders: performer choice, status history, sample photos, "new matching orders" marker

Revision ID: b5e8c2d4f6a9
Revises: a3d6f9b2c4e7
Create Date: 2026-12-25 20:00:00

"""
from alembic import op
import sqlalchemy as sa


revision = 'b5e8c2d4f6a9'
down_revision = 'a3d6f9b2c4e7'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('orders') as batch:
        batch.add_column(sa.Column('chosen_id', sa.Integer(), nullable=True))
        batch.create_foreign_key('fk_orders_chosen_id_users', 'users', ['chosen_id'], ['id'])
    with op.batch_alter_table('users') as batch:
        batch.add_column(sa.Column('orders_seen_at', sa.DateTime(), nullable=True))
    op.create_table(
        'order_photos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Integer(), nullable=False),
        sa.Column('position', sa.Integer(), nullable=False),
        sa.Column('webp', sa.LargeBinary(), nullable=False),
        sa.ForeignKeyConstraint(['order_id'], ['orders.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_order_photos_order_id', 'order_photos', ['order_id'])
    op.create_table(
        'order_events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Integer(), nullable=False),
        sa.Column('kind', sa.String(length=12), nullable=False),
        sa.Column('actor_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['order_id'], ['orders.id']),
        sa.ForeignKeyConstraint(['actor_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_order_events_order_id', 'order_events', ['order_id'])


def downgrade():
    op.drop_index('ix_order_events_order_id', table_name='order_events')
    op.drop_table('order_events')
    op.drop_index('ix_order_photos_order_id', table_name='order_photos')
    op.drop_table('order_photos')
    with op.batch_alter_table('users') as batch:
        batch.drop_column('orders_seen_at')
    with op.batch_alter_table('orders') as batch:
        batch.drop_constraint('fk_orders_chosen_id_users', type_='foreignkey')
        batch.drop_column('chosen_id')
