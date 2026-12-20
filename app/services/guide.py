"""Huquq va yordam: rights & support guide articles and hotlines (admin-editable)."""
import re
from datetime import date

from markupsafe import Markup, escape
from sqlalchemy import or_, select

from ..extensions import db
from ..models import GUIDE_CATEGORIES, GuideArticle, Hotline
from . import ValidationError, clean_text

_SLUG = re.compile(r"[^a-z0-9]+")


def slugify(text: str) -> str:
    text = text.lower().replace("ʻ", "").replace("'", "").replace("’", "")
    return _SLUG.sub("-", text).strip("-")[:80] or "maqola"


def render_body(text: str) -> Markup:
    """Plain text -> safe HTML: blank-line paragraphs; lines starting with "• " or "- " become a list."""
    html, items = [], []

    def flush_list():
        if items:
            html.append("<ul>" + "".join(f"<li>{escape(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for block in (text or "").replace("\r", "").split("\n\n"):
        for line in block.split("\n"):
            s = line.strip()
            if s.startswith(("• ", "- ")):
                items.append(s[2:].strip())
            elif s:
                flush_list()
                html.append(f"<p>{escape(s)}</p>")
        flush_list()
    return Markup("".join(html))


def public_articles(category: str | None = None, q: str | None = None):
    stmt = select(GuideArticle).where(GuideArticle.published.is_(True)).order_by(GuideArticle.position, GuideArticle.id)
    if category in GUIDE_CATEGORIES:
        stmt = stmt.where(GuideArticle.category == category)
    q = clean_text(q, max_len=60)
    if not q:
        return db.session.scalars(stmt).all()
    # match the text the visitor actually sees (Uzbek, or the Russian version of built-in articles)
    needle = q.lower()
    return [a for a in db.session.scalars(stmt).all()
            if any(needle in (v or "").lower() for f in ("title", "summary", "body")
                   for v in (getattr(a, f), guide_text(a, f)))]


def hotlines():
    return db.session.scalars(select(Hotline).where(Hotline.active.is_(True)).order_by(Hotline.position, Hotline.id)).all()


def _https(url: str) -> bool:
    return url.startswith("https://") and len(url) <= 500 and not any(c in url for c in ' "<>\n\r')


def save_article(form, article: GuideArticle | None = None) -> GuideArticle:
    errors = {}
    title = clean_text(form.get("title"), max_len=160)
    summary = clean_text(form.get("summary"), max_len=400)
    body = (form.get("body") or "").strip()
    category = form.get("category")
    source_name = clean_text(form.get("source_name"), max_len=160)
    source_url = (form.get("source_url") or "").strip()
    if not (5 <= len(title) <= 160):
        errors["title"] = "err.opp_title"
    if not (10 <= len(summary) <= 400):
        errors["summary"] = "err.guide_summary"
    if not (30 <= len(body) <= 10000):
        errors["body"] = "err.guide_body"
    if category not in GUIDE_CATEGORIES:
        errors["category"] = "err.category"
    if not (2 <= len(source_name) <= 160):
        errors["source_name"] = "err.opp_source"
    if not _https(source_url):
        errors["source_url"] = "err.supplies_url"
    try:
        checked = date.fromisoformat(form.get("checked_on") or date.today().isoformat())
    except ValueError:
        errors["checked_on"] = "err.deadline"
        checked = date.today()
    extra = []
    for line in (form.get("extra_sources") or "").splitlines():
        if "|" in line:
            name, url = (p.strip() for p in line.split("|", 1))
            if name and _https(url):
                extra.append([name[:160], url])
            else:
                errors["extra_sources"] = "err.extra_sources"
    if errors:
        raise ValidationError(errors)
    if article is None:
        slug = base = slugify(title)
        n = 2
        while db.session.scalar(select(GuideArticle.id).where(GuideArticle.slug == slug)):
            slug, n = f"{base}-{n}", n + 1
        article = GuideArticle(slug=slug)
        db.session.add(article)
    article.title, article.summary, article.body, article.category = title, summary, body, category
    article.source_name, article.source_url, article.extra_sources, article.checked_on = source_name, source_url, extra, checked
    article.published = form.get("published") == "yes"
    try:
        article.position = int(form.get("position") or 0)
    except ValueError:
        article.position = 0
    db.session.commit()
    return article


def save_hotline(form) -> Hotline:
    number = re.sub(r"[^\d+ -]", "", form.get("number") or "").strip()
    label = clean_text(form.get("label"), max_len=120)
    desc = clean_text(form.get("description"), max_len=300)
    errors = {}
    if not (2 <= len(number) <= 20):
        errors["number"] = "err.hotline_number"
    if not (2 <= len(label) <= 120):
        errors["label"] = "err.opp_source"
    if errors:
        raise ValidationError(errors)
    h = Hotline(number=number, label=label, description=desc,
                position=(db.session.scalar(select(db.func.max(Hotline.position))) or 0) + 1)
    db.session.add(h)
    db.session.commit()
    return h


def seed_guide() -> dict[str, int]:
    from ..content import rights_guide as g

    created = {"articles": 0, "hotlines": 0}
    for pos, a in enumerate(g.ARTICLES):
        if db.session.scalar(select(GuideArticle.id).where(GuideArticle.slug == a["slug"])):
            continue
        data = dict(a)
        checked = data.pop("checked_on", g.CHECKED)
        db.session.add(GuideArticle(position=pos, checked_on=checked, published=True, **data))
        created["articles"] += 1
    if not db.session.scalar(select(Hotline.id)):
        for pos, (number, label, desc) in enumerate(g.HOTLINES):
            db.session.add(Hotline(number=number, label=label, description=desc, position=pos))
            created["hotlines"] += 1
    db.session.commit()
    return created


# ---------------------------------------------------------------- Russian version of the built-in texts

def _same(a: str | None, b: str | None) -> bool:
    return " ".join((a or "").split()) == " ".join((b or "").split())


def guide_text(article, field: str) -> str:
    """Russian title/summary/body for a built-in article while its Uzbek text is still the original;
    an article the admin rewrote (or added) is shown as written."""
    value = getattr(article, field)
    from ..i18n import current_language
    if current_language() != "ru":
        return value
    from ..content import rights_guide as g
    from ..content.rights_guide_ru import ARTICLES_RU
    original = next((a for a in g.ARTICLES if a["slug"] == article.slug), None)
    ru = ARTICLES_RU.get(article.slug)
    if original and ru and _same(value, original.get(field)):
        return ru[field]
    return value


def hotline_text(hotline, field: str) -> str:
    value = getattr(hotline, field)
    from ..i18n import current_language
    if current_language() != "ru":
        return value
    from ..content import rights_guide as g
    from ..content.rights_guide_ru import HOTLINES_RU
    original = next((h for h in g.HOTLINES if h[0] == hotline.number), None)
    ru = HOTLINES_RU.get(hotline.number)
    if original and ru:
        idx = {"label": 1, "description": 2}[field]
        if _same(value, original[idx]):
            return ru[idx - 1]
    return value
