"""handmade marketplace: products, photos, reports

Revision ID: c4e8a1b9d2f6
Revises: b3f1c8d2e4a7
Create Date: 2026-12-20 18:00:00

"""
from alembic import op
import sqlalchemy as sa


revision = 'c4e8a1b9d2f6'
down_revision = 'b3f1c8d2e4a7'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'products',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('seller_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('category', sa.String(length=20), nullable=False),
        sa.Column('price', sa.Integer(), nullable=False),
        sa.Column('region', sa.String(length=40), nullable=False),
        sa.Column('district', sa.String(length=80), nullable=True),
        sa.Column('delivery', sa.String(length=20), nullable=False),
        sa.Column('telegram', sa.String(length=40), nullable=True),
        sa.Column('show_phone', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('status', sa.String(length=10), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['seller_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table('products', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_products_seller_id'), ['seller_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_products_category'), ['category'], unique=False)
        batch_op.create_index(batch_op.f('ix_products_region'), ['region'], unique=False)
        batch_op.create_index(batch_op.f('ix_products_status'), ['status'], unique=False)
        batch_op.create_index(batch_op.f('ix_products_created_at'), ['created_at'], unique=False)
    op.create_table(
        'product_photos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('position', sa.Integer(), nullable=False),
        sa.Column('webp', sa.LargeBinary(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['product_id'], ['products.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table('product_photos', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_product_photos_product_id'), ['product_id'], unique=False)
    op.create_table(
        'product_reports',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('reason', sa.String(length=20), nullable=False),
        sa.Column('note', sa.String(length=300), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['product_id'], ['products.id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('product_id', 'user_id', name='uq_product_report_once'),
    )
    with op.batch_alter_table('product_reports', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_product_reports_product_id'), ['product_id'], unique=False)


def downgrade():
    with op.batch_alter_table('product_reports', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_product_reports_product_id'))
    op.drop_table('product_reports')
    with op.batch_alter_table('product_photos', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_product_photos_product_id'))
    op.drop_table('product_photos')
    with op.batch_alter_table('products', schema=None) as batch_op:
        for ix in ('created_at', 'status', 'region', 'category', 'seller_id'):
            batch_op.drop_index(batch_op.f(f'ix_products_{ix}'))
    op.drop_table('products')
