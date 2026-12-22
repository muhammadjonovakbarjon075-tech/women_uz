"""guide: order built-in articles business first, then education

Revision ID: e1b4c7d9a2f5
Revises: d7a2e5c1f3b8
Create Date: 2026-12-22 12:05:00

"""
from alembic import op
import sqlalchemy as sa


revision = 'e1b4c7d9a2f5'
down_revision = 'd7a2e5c1f3b8'
branch_labels = None
depends_on = None


def upgrade():
    from app.content import rights_guide as g

    articles = sa.table("guide_articles", sa.column("slug", sa.String), sa.column("position", sa.Integer))
    conn = op.get_bind()
    for pos, a in enumerate(g.ARTICLES):
        conn.execute(articles.update().where(articles.c.slug == a["slug"]).values(position=pos))


def downgrade():
    pass
