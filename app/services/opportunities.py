"""Imkoniyatlar: grants, courses, programmes, contests and news for women.

Entries come from two places:
* admins add them by hand (published immediately or saved as a draft);
* RSS feeds the admin trusts - imported as DRAFTS, so nothing appears on the site
  until an admin reads and publishes it.
Entries whose deadline has passed are archived automatically.
"""
import html
import re
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser

import feedparser
import requests
from sqlalchemy import or_, select, update

from ..extensions import db
from ..models import OPPORTUNITY_CATEGORIES, SCOPE_REGIONS, Opportunity, RssFeed, User
from . import ValidationError, clean_text
from .auth import REGIONS

ALL_REGIONS = SCOPE_REGIONS + REGIONS
SOON_DAYS = 14
FEED_TIMEOUT = 15
MAX_ITEMS_PER_FEED = 50


class _TextOnly(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data):
        self.parts.append(data)


def strip_html(value: str, *, max_len: int = 1200) -> str:
    """Feed summaries are HTML from other sites: keep plain text only."""
    parser = _TextOnly()
    try:
        parser.feed(value or "")
    except Exception:  # noqa: BLE001 - malformed HTML: fall back to a crude strip
        return re.sub(r"<[^>]+>", " ", html.unescape(value or ""))[:max_len].strip()
    text = " ".join(" ".join(parser.parts).split())
    return text[:max_len].rstrip() + ("…" if len(text) > max_len else "")


def _valid_url(url: str) -> bool:
    return url.startswith("https://") and len(url) <= 500 and not any(c in url for c in ' "<>\n\r')


def _parse_date(value) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        raise ValidationError({"date": "err.deadline"}) from None


# ---------------------------------------------------------------- public listing

def archive_expired(today: date | None = None) -> int:
    today = today or date.today()
    result = db.session.execute(
        update(Opportunity)
        .where(Opportunity.status == "active", Opportunity.deadline.is_not(None), Opportunity.deadline < today)
        .values(status="archived")
    )
    db.session.commit()
    return result.rowcount or 0


def public_list(*, category=None, region=None, when=None, archived=False, scope=None, today: date | None = None, limit=100):
    """scope: "uz" — O'zbekiston (nationwide + regions), "jahon" — international, None — all."""
    today = today or date.today()
    archive_expired(today)
    stmt = select(Opportunity).where(Opportunity.status == ("archived" if archived else "active"))
    if scope == "uz":
        stmt = stmt.where(Opportunity.region != "Xalqaro")
    elif scope == "jahon":
        stmt = stmt.where(Opportunity.region == "Xalqaro")
    if category in OPPORTUNITY_CATEGORIES:
        stmt = stmt.where(Opportunity.category == category)
    if region in ALL_REGIONS:
        # A regional filter also shows nationwide entries - they apply to everyone.
        stmt = stmt.where(or_(Opportunity.region == region, Opportunity.region == "Butun O'zbekiston"))
    if when == "soon":
        stmt = stmt.where(Opportunity.deadline.is_not(None), Opportunity.deadline <= today + timedelta(days=SOON_DAYS))
    elif when == "nodeadline":
        stmt = stmt.where(Opportunity.deadline.is_(None))
    if archived:
        stmt = stmt.order_by(Opportunity.deadline.desc().nullslast(), Opportunity.created_at.desc())
    else:
        stmt = stmt.order_by(Opportunity.deadline.asc().nullslast(), Opportunity.created_at.desc())
    return db.session.scalars(stmt.limit(limit)).all()


def counts_by_scope() -> dict[str, int]:
    archive_expired()
    rows = db.session.scalars(select(Opportunity.region).where(Opportunity.status == "active")).all()
    jahon = sum(1 for r in rows if r == "Xalqaro")
    return {"all": len(rows), "jahon": jahon, "uz": len(rows) - jahon}


def days_left(item: Opportunity, today: date | None = None) -> int | None:
    if item.deadline is None:
        return None
    return (item.deadline - (today or date.today())).days


# ---------------------------------------------------------------- admin editing

def save_opportunity(form, *, user: User, item: Opportunity | None = None) -> Opportunity:
    errors: dict[str, str] = {}
    title = clean_text(form.get("title"), max_len=200)
    summary = (form.get("summary") or "").strip()
    category = form.get("category")
    region = form.get("region")
    source_name = clean_text(form.get("source_name"), max_len=120)
    source_url = (form.get("source_url") or "").strip()
    status = form.get("status", "draft")

    if not (5 <= len(title) <= 200):
        errors["title"] = "err.opp_title"
    if len(summary) > 3000:
        errors["summary"] = "err.opp_summary"
    if category not in OPPORTUNITY_CATEGORIES:
        errors["category"] = "err.category"
    if region not in ALL_REGIONS:
        errors["region"] = "err.region"
    if not (2 <= len(source_name) <= 120):
        errors["source_name"] = "err.opp_source"
    if not _valid_url(source_url):
        errors["source_url"] = "err.supplies_url"
    if status not in ("draft", "active", "archived"):
        errors["status"] = "err.action"
    try:
        deadline = _parse_date(form.get("deadline"))
    except ValidationError:
        errors["deadline"] = "err.deadline"
        deadline = None
    try:
        published_on = _parse_date(form.get("published_on"))
    except ValidationError:
        errors["published_on"] = "err.deadline"
        published_on = None
    if status == "active" and deadline and deadline < date.today():
        errors["deadline"] = "err.deadline_past"
    if errors:
        raise ValidationError(errors)

    if item is None:
        item = Opportunity(origin="manual", created_by_id=user.id)
        db.session.add(item)
    item.title, item.summary, item.category, item.region = title, summary, category, region
    item.source_name, item.source_url, item.deadline, item.published_on = source_name, source_url, deadline, published_on
    item.status = status
    db.session.commit()
    return item


def set_status(item: Opportunity, status: str) -> None:
    if status not in ("draft", "active", "archived"):
        raise ValidationError({"status": "err.action"})
    if status == "active" and item.deadline and item.deadline < date.today():
        raise ValidationError({"deadline": "err.deadline_past"})
    item.status = status
    db.session.commit()


def admin_list(status: str | None):
    stmt = select(Opportunity).order_by(Opportunity.created_at.desc())
    if status in ("draft", "active", "archived"):
        stmt = stmt.where(Opportunity.status == status)
    return db.session.scalars(stmt.limit(300)).all()


# ---------------------------------------------------------------- RSS

def add_feed(form) -> RssFeed:
    name = clean_text(form.get("name"), max_len=120)
    url = (form.get("url") or "").strip()
    category = form.get("default_category") or "yangilik"
    region = form.get("default_region") or "Butun O'zbekiston"
    errors = {}
    if not (2 <= len(name) <= 120):
        errors["name"] = "err.opp_source"
    if not _valid_url(url):
        errors["url"] = "err.supplies_url"
    elif db.session.scalar(select(RssFeed).where(RssFeed.url == url)):
        errors["url"] = "err.feed_exists"
    if category not in OPPORTUNITY_CATEGORIES:
        errors["default_category"] = "err.category"
    if region not in ALL_REGIONS:
        errors["default_region"] = "err.region"
    if errors:
        raise ValidationError(errors)
    feed = RssFeed(name=name, url=url, default_category=category, default_region=region)
    db.session.add(feed)
    db.session.commit()
    return feed


def _entry_date(entry) -> date | None:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if not parsed:
        return None
    try:
        return date(parsed.tm_year, parsed.tm_mon, parsed.tm_mday)
    except (ValueError, AttributeError):
        return None


def import_feed(feed: RssFeed, *, fetch=None) -> int:
    """Fetch one feed and store new items as drafts. Returns the number of new drafts.

    `fetch(url) -> bytes` can be injected for tests; by default the feed is downloaded with requests.
    """
    try:
        if fetch is None:
            resp = requests.get(feed.url, timeout=FEED_TIMEOUT, headers={"User-Agent": "WomenUZ-RSS/1.0"})
            resp.raise_for_status()
            content = resp.content
        else:
            content = fetch(feed.url)
        parsed = feedparser.parse(content)
        if parsed.bozo and not parsed.entries:
            raise ValueError("RSS o'qib bo'lmadi")
    except Exception as exc:  # noqa: BLE001 - record the problem, never crash the admin page
        feed.last_error = str(exc)[:300]
        feed.last_fetched_at = datetime.now(timezone.utc)
        db.session.commit()
        return 0

    created = 0
    for entry in parsed.entries[:MAX_ITEMS_PER_FEED]:
        link = (entry.get("link") or "").strip()
        guid = (entry.get("id") or link or "").strip()[:500]
        title = clean_text(strip_html(entry.get("title", ""), max_len=200), max_len=200)[:200]
        if not guid or not title or not _valid_url(link):
            continue  # only https links are kept
        if db.session.scalar(select(Opportunity.id).where(Opportunity.external_id == guid)):
            continue
        db.session.add(Opportunity(
            title=title, summary=strip_html(entry.get("summary", "")), category=feed.default_category,
            region=feed.default_region, source_name=feed.name, source_url=link, published_on=_entry_date(entry),
            status="draft", origin="rss", external_id=guid, feed_id=feed.id,
        ))
        created += 1
    feed.last_error = None
    feed.last_fetched_at = datetime.now(timezone.utc)
    db.session.commit()
    return created


def import_all_feeds(*, fetch=None) -> dict[str, int]:
    feeds = db.session.scalars(select(RssFeed).where(RssFeed.active.is_(True))).all()
    return {feed.name: import_feed(feed, fetch=fetch) for feed in feeds}


def seed_drafts() -> int:
    """Insert researched opportunities, published (owner approved, see opportunity_drafts). Idempotent.

    Seed items still waiting as drafts in an older database are published too; anything an admin
    archived or edited into another status is left alone."""
    from ..content.opportunity_drafts import DRAFTS

    created = 0
    for d in DRAFTS:
        existing = db.session.scalar(select(Opportunity).where(Opportunity.external_id == d["key"]))
        if existing:
            if existing.status == "draft" and existing.origin == "seed":
                existing.status = "active"
            continue
        db.session.add(Opportunity(
            title=d["title"], summary=d["summary"], category=d["category"], region=d["region"],
            deadline=d["deadline"], source_name=d["source_name"], source_url=d["source_url"],
            status="active", origin="seed", external_id=d["key"],
        ))
        created += 1
    db.session.commit()
    return created
