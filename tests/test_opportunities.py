import html
from datetime import date, timedelta

from sqlalchemy import select

from app.extensions import db
from app.models import Opportunity, RssFeed
from app.services import opportunities as svc

from .conftest import login

RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Test</title>
<item><title>Ayollar uchun grant &lt;b&gt;2027&lt;/b&gt;</title><link>https://example.org/grant-1</link>
<guid>https://example.org/grant-1</guid><description>&lt;p&gt;Grant haqida &lt;script&gt;alert(1)&lt;/script&gt;ma'lumot&lt;/p&gt;</description>
<pubDate>Tue, 24 Nov 2026 10:00:00 GMT</pubDate></item>
<item><title>Xavfli havola</title><link>http://insecure.example/x</link></item>
<item><title>Ikkinchi kurs</title><link>https://example.org/kurs-2</link></item>
</channel></rss>"""


def form(**over):
    data = {"title": "Ayol tadbirkorlar uchun grant", "summary": "Qisqa mazmun", "category": "grant",
            "region": "Butun O'zbekiston", "source_name": "Rasmiy sayt", "source_url": "https://example.org/g",
            "deadline": (date.today() + timedelta(days=5)).isoformat(), "published_on": "", "status": "active"}
    data.update(over)
    return data


def test_public_page_empty(client):
    resp = client.get("/imkoniyatlar/")
    assert resp.status_code == 200 and "Hozircha amaldagi imkoniyat yo'q" in html.unescape(resp.get_data(as_text=True))


def test_admin_only(client, user):
    login(client)
    assert client.get("/imkoniyatlar/admin").status_code == 403
    assert client.post("/imkoniyatlar/admin/yangi", data=form()).status_code == 403


def test_admin_create_and_public_filters(client, admin):
    login(client, phone="909998877")
    assert client.post("/imkoniyatlar/admin/yangi", data=form()).status_code == 302
    client.post("/imkoniyatlar/admin/yangi", data=form(title="Samarqanddagi kurs", category="kurs", region="Samarqand",
                                                       deadline=(date.today() + timedelta(days=60)).isoformat()))
    client.post("/imkoniyatlar/admin/yangi", data=form(title="Qoralama yozuv", status="draft"))
    page = html.unescape(client.get("/imkoniyatlar/").get_data(as_text=True))
    assert "Ayol tadbirkorlar" in page and "Samarqanddagi kurs" in page and "Qoralama yozuv" not in page
    assert "5 kun qoldi" in page
    page = client.get("/imkoniyatlar/?turi=kurs").get_data(as_text=True)
    assert "Samarqanddagi kurs" in page and "Ayol tadbirkorlar" not in page
    # regional filter also shows nationwide entries
    page = client.get("/imkoniyatlar/?hudud=Buxoro").get_data(as_text=True)
    assert "Ayol tadbirkorlar" in page and "Samarqanddagi kurs" not in page
    page = client.get("/imkoniyatlar/?muddat=soon").get_data(as_text=True)
    assert "Ayol tadbirkorlar" in page and "Samarqanddagi kurs" not in page


def test_validation(client, admin):
    login(client, phone="909998877")
    resp = client.post("/imkoniyatlar/admin/yangi", data=form(title="ab", source_url="javascript:alert(1)",
                                                               category="x", deadline="2000-01-01"))
    assert resp.status_code == 400
    assert db.session.scalar(select(Opportunity)) is None


def test_expired_are_archived(app, admin):
    item = Opportunity(title="Eski", category="grant", region="Xalqaro", source_name="S", source_url="https://e.org",
                       status="active", deadline=date.today() - timedelta(days=1))
    fresh = Opportunity(title="Yangi", category="grant", region="Xalqaro", source_name="S", source_url="https://e.org/2",
                        status="active", deadline=date.today())
    db.session.add_all([item, fresh])
    db.session.commit()
    items = svc.public_list()
    assert [i.title for i in items] == ["Yangi"]
    assert item.status == "archived"
    assert [i.title for i in svc.public_list(archived=True)] == ["Eski"]


def test_draft_hidden_from_public(client, admin):
    item = Opportunity(title="Qoralama", category="grant", region="Xalqaro", source_name="S",
                       source_url="https://e.org", status="draft")
    db.session.add(item)
    db.session.commit()
    assert client.get(f"/imkoniyatlar/{item.id}").status_code == 404
    login(client, phone="909998877")
    assert client.get(f"/imkoniyatlar/{item.id}").status_code == 200


def test_rss_import_as_drafts_sanitized_and_deduplicated(app):
    feed = RssFeed(name="Test manba", url="https://example.org/rss", default_category="grant", default_region="Xalqaro")
    db.session.add(feed)
    db.session.commit()
    n = svc.import_feed(feed, fetch=lambda url: RSS)
    assert n == 2  # http link skipped
    items = db.session.scalars(select(Opportunity).order_by(Opportunity.id)).all()
    assert all(i.status == "draft" and i.origin == "rss" for i in items)
    assert items[0].title == "Ayollar uchun grant 2027"
    assert "<" not in items[0].summary and ">" not in items[0].summary  # HTML stripped to plain text
    assert items[0].summary.startswith("Grant haqida")
    assert items[0].published_on == date(2026, 11, 24)
    assert svc.import_feed(feed, fetch=lambda url: RSS) == 0  # no duplicates
    assert feed.last_error is None and feed.last_fetched_at is not None


def test_rss_failure_is_recorded(app):
    feed = RssFeed(name="Buzuq", url="https://example.org/bad")
    db.session.add(feed)
    db.session.commit()

    def boom(url):
        raise ConnectionError("tarmoq yo'q")

    assert svc.import_feed(feed, fetch=boom) == 0
    assert "tarmoq" in feed.last_error


def test_admin_feed_management(client, admin):
    login(client, phone="909998877")
    assert client.post("/imkoniyatlar/admin/rss", data={"name": "X", "url": "http://bad"}).status_code == 400
    assert client.post("/imkoniyatlar/admin/rss", data={"name": "Manba", "url": "https://example.org/feed",
                                                        "default_category": "kurs", "default_region": "Xalqaro"}).status_code == 302
    feed = db.session.scalar(select(RssFeed))
    client.post(f"/imkoniyatlar/admin/rss/{feed.id}", data={"action": "toggle"})
    assert feed.active is False


def test_publish_draft_and_delete(client, admin):
    item = Opportunity(title="RSS qoralama", category="grant", region="Xalqaro", source_name="S",
                       source_url="https://e.org", status="draft")
    db.session.add(item)
    db.session.commit()
    login(client, phone="909998877")
    client.post(f"/imkoniyatlar/admin/{item.id}/holat", data={"action": "active"})
    assert item.status == "active"
    client.post(f"/imkoniyatlar/admin/{item.id}/holat", data={"action": "delete"})
    assert db.session.get(Opportunity, item.id) is None
