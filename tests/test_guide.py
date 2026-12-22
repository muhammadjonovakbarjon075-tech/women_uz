import html

from sqlalchemy import select

from app.extensions import db
from app.models import GuideArticle, Hotline, Opportunity
from app.services import guide as svc
from app.services import opportunities as opp

from .conftest import login


def test_seed_guide_idempotent_and_sourced(app):
    created = svc.seed_guide()
    assert created["articles"] >= 9 and created["hotlines"] == 5
    assert svc.seed_guide() == {"articles": 0, "hotlines": 0}
    for a in db.session.scalars(select(GuideArticle)):
        assert a.source_url.startswith("https://") and a.checked_on is not None


def test_guide_pages(client, app):
    svc.seed_guide()
    page = html.unescape(client.get("/mahalla/huquq").get_data(as_text=True))
    assert "Foydali raqamlar" in page and "1198" in page and "1146" not in page
    assert "Zo'ravonlik" not in page and "Aliment" not in page
    assert "O'zini o'zi band qilish yoki YaTT" in page
    page = html.unescape(client.get("/mahalla/huquq?bolim=talim").get_data(as_text=True))
    assert "Bepul IT kurslari" in page and "YaTT" not in page
    page = html.unescape(client.get("/mahalla/huquq?q=subsidiya").get_data(as_text=True))
    assert "imtiyozli kredit va subsidiya" in page
    art = html.unescape(client.get("/mahalla/huquq/ozini-ozi-band-qilish-yoki-yatt").get_data(as_text=True))
    assert "1 foiz" in art and "gov.uz" in art and "yuridik yoki moliyaviy maslahat emas" in art
    assert "<li>" in art  # bullet lines rendered as a list
    assert client.get("/mahalla/huquq/yoq").status_code == 404
    assert client.get("/mahalla/huquq/aliment").status_code == 404
    assert "Biznes va ta'lim yo'riqnomalari" in html.unescape(client.get("/mahalla/").get_data(as_text=True))


def test_guide_has_only_business_and_education(app):
    from app.content import rights_guide as g
    svc.seed_guide()
    assert {a.category for a in svc.public_articles()} == {"tadbirkorlik", "talim"}
    assert not set(g.RETIRED_SLUGS) & {a["slug"] for a in g.ARTICLES}
    assert not set(g.RETIRED_HOTLINES) & {h[0] for h in g.HOTLINES}
    for a in g.ARTICLES:
        text = (a["title"] + a["summary"] + a["body"]).lower()
        assert "zo'ravon" not in text and "aliment" not in text, a["slug"]


def test_render_body_escapes_html():
    out = str(svc.render_body("Salom <script>x</script>\n\n• bir\n• ikki"))
    assert "<script>" not in out and "&lt;script&gt;" in out and out.count("<li>") == 2


def test_admin_manages_articles_and_hotlines(client, admin, user):
    svc.seed_guide()
    login(client)
    assert client.get("/mahalla/admin/huquq").status_code == 403
    client.post("/kirish/chiqish")
    login(client, phone="909998877")
    form = {"title": "Meros huquqi", "category": "tadbirkorlik", "summary": "Meros bo'yicha qisqa ma'lumot uchun.",
            "body": "Bu maqola meros masalalari haqida qisqa yo'riqnoma beradi.", "source_name": "Lex.uz",
            "source_url": "https://lex.uz", "checked_on": "2026-11-26", "published": "yes",
            "extra_sources": "Gov.uz | https://gov.uz"}
    assert client.post("/mahalla/admin/huquq/yangi", data=dict(form, source_url="http://x")).status_code == 400
    assert client.post("/mahalla/admin/huquq/yangi", data=dict(form, extra_sources="yomon qator | http://x")).status_code == 400
    resp = client.post("/mahalla/admin/huquq/yangi", data=form)
    assert resp.status_code == 302
    a = db.session.scalar(select(GuideArticle).where(GuideArticle.title == "Meros huquqi"))
    assert a.slug == "meros-huquqi" and a.extra_sources == [["Gov.uz", "https://gov.uz"]]
    # unpublish hides it
    client.post(f"/mahalla/admin/huquq/{a.id}", data=dict(form, published=""))
    client.post("/kirish/chiqish")
    assert client.get("/mahalla/huquq/meros-huquqi").status_code == 404
    login(client, phone="909998877")
    client.post("/mahalla/admin/huquq", data={"action": "add_hotline", "number": "1003", "label": "Sinov liniyasi"})
    h = db.session.scalar(select(Hotline).where(Hotline.number == "1003"))
    assert h is not None
    client.post("/mahalla/admin/huquq", data={"action": "toggle_hotline", "id": h.id})
    assert h.active is False
    assert "Sinov liniyasi" not in client.get("/mahalla/huquq").get_data(as_text=True)


def test_seeded_opportunities_are_published(client, app):
    assert opp.seed_drafts() >= 5
    assert opp.seed_drafts() == 0
    assert all(o.status == "active" and o.origin == "seed" for o in db.session.scalars(select(Opportunity)))
    # an item without a deadline never expires, so this check does not depend on today's date
    assert "4 000 ta qo" in client.get("/imkoniyatlar/").get_data(as_text=True)


def test_seed_publishes_old_drafts_but_respects_admin_choices(app):
    opp.seed_drafts()
    items = db.session.scalars(select(Opportunity).order_by(Opportunity.id)).all()
    items[0].status = "draft"      # left over from an older version of the seed
    items[1].status = "archived"   # an admin archived it on purpose
    db.session.commit()
    opp.seed_drafts()
    assert items[0].status == "active" and items[1].status == "archived"


def test_scope_filter(client, app):
    from datetime import date, timedelta
    d = date.today() + timedelta(days=30)
    db.session.add_all([
        Opportunity(title="Xalqaro grant", category="grant", region="Xalqaro", source_name="S", source_url="https://a.org", status="active", deadline=d),
        Opportunity(title="Mahalliy kurs", category="kurs", region="Buxoro", source_name="S", source_url="https://b.uz", status="active", deadline=d),
    ])
    db.session.commit()
    world = client.get("/imkoniyatlar/?doira=jahon").get_data(as_text=True)
    assert "Xalqaro grant" in world and "Mahalliy kurs" not in world
    uz = client.get("/imkoniyatlar/?doira=uz").get_data(as_text=True)
    assert "Mahalliy kurs" in uz and "Xalqaro grant" not in uz
    assert opp.counts_by_scope() == {"all": 2, "jahon": 1, "uz": 1}
