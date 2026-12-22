"""guide: keep business and education only; hide retired family-law articles and hotlines

Hides (does not delete) the built-in articles and hotlines that were removed from the content,
refreshes the built-in credit article and adds the new "useful numbers". Admin-added rows are untouched.

Revision ID: d7a2e5c1f3b8
Revises: c4e8a1b9d2f6
Create Date: 2026-12-22 12:00:00

"""
from alembic import op
import sqlalchemy as sa


revision = 'd7a2e5c1f3b8'
down_revision = 'c4e8a1b9d2f6'
branch_labels = None
depends_on = None

RETIRED_SLUGS = ("zoravonlikdan-himoya-himoya-orderi", "qayerga-murojaat-qilish", "homiladorlik-va-tugish-tatili",
                 "aliment", "bolalar-nafaqasi-va-moddiy-yordam")
RETIRED_HOTLINES = ("1146", "102", "103")
OLD_CREDIT_TITLE = "Ayollar tadbirkorligi uchun imtiyozli kreditlar"


def upgrade():
    from app.content import rights_guide as g

    conn = op.get_bind()
    articles = sa.table("guide_articles", sa.column("slug", sa.String), sa.column("published", sa.Boolean),
                        sa.column("title", sa.String), sa.column("summary", sa.String), sa.column("body", sa.Text),
                        sa.column("source_name", sa.String), sa.column("source_url", sa.String),
                        sa.column("extra_sources", sa.JSON), sa.column("checked_on", sa.Date))
    hotlines = sa.table("hotlines", sa.column("number", sa.String), sa.column("label", sa.String),
                        sa.column("description", sa.String), sa.column("position", sa.Integer),
                        sa.column("active", sa.Boolean))

    conn.execute(articles.update().where(articles.c.slug.in_(RETIRED_SLUGS)).values(published=False))

    # refresh the built-in credit article only if the admin has not rewritten it
    credit = next(a for a in g.ARTICLES if a["slug"] == "ayollar-tadbirkorligi-kreditlar")
    conn.execute(articles.update()
                 .where(articles.c.slug == credit["slug"], articles.c.title == OLD_CREDIT_TITLE)
                 .values(title=credit["title"], summary=credit["summary"], body=credit["body"],
                         source_name=credit["source_name"], source_url=credit["source_url"],
                         extra_sources=credit["extra_sources"], checked_on=credit["checked_on"]))

    # built-in articles follow the content order: business first, then education
    positioned = sa.table("guide_articles", sa.column("slug", sa.String), sa.column("position", sa.Integer))
    for pos, a in enumerate(g.ARTICLES):
        conn.execute(positioned.update().where(positioned.c.slug == a["slug"]).values(position=pos))

    # on an empty database seed-content adds the hotlines itself
    if conn.execute(sa.select(sa.func.count()).select_from(hotlines)).scalar():
        conn.execute(hotlines.update().where(hotlines.c.number.in_(RETIRED_HOTLINES)).values(active=False))
        existing = {r[0] for r in conn.execute(sa.select(hotlines.c.number))}
        for pos, (number, label, desc) in enumerate(g.HOTLINES):
            if number in existing:
                conn.execute(hotlines.update().where(hotlines.c.number == number).values(position=pos))
            else:
                conn.execute(hotlines.insert().values(number=number, label=label, description=desc,
                                                      position=pos, active=True))


def downgrade():
    conn = op.get_bind()
    articles = sa.table("guide_articles", sa.column("slug", sa.String), sa.column("published", sa.Boolean))
    hotlines = sa.table("hotlines", sa.column("number", sa.String), sa.column("active", sa.Boolean))
    conn.execute(articles.update().where(articles.c.slug.in_(RETIRED_SLUGS)).values(published=True))
    conn.execute(hotlines.update().where(hotlines.c.number.in_(RETIRED_HOTLINES)).values(active=True))
