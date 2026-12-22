import html
import io

from sqlalchemy import select

from app.extensions import db
from app.models import Mahalla, MahallaMessage, MahallaPost, User
from app.services import mahalla as svc

from .conftest import login, make_user


def mfy(name="Navro'z", region="Samarqand", district="Samarqand shahri"):
    m = Mahalla(name=name, region=region, district=district)
    db.session.add(m)
    db.session.commit()
    return m


def test_no_mahallas_are_prefilled(client):
    assert db.session.scalar(select(Mahalla)) is None
    assert client.get("/mahalla/").status_code == 200


def test_search_and_page(client, app):
    m = mfy()
    mfy("Bog'ishamol", "Toshkent shahri", "Yunusobod")
    page = html.unescape(client.get("/mahalla/?hudud=Samarqand&tanlash=1").get_data(as_text=True))
    assert "Navro'z" in page and "Bog'ishamol" not in page
    page = html.unescape(client.get(f"/mahalla/{m.id}").get_data(as_text=True))
    assert "faoli hali platformaga ulanmagan" in page


def test_admin_adds_and_imports_csv(client, admin):
    login(client, phone="909998877")
    assert client.post("/mahalla/admin", data={"name": "Navro'z", "region": "Samarqand", "district": "Urgut"}).status_code == 302
    assert client.post("/mahalla/admin", data={"name": "Navro'z", "region": "Samarqand", "district": "Urgut"}).status_code == 400
    csv_bytes = "name,region,district\nIstiqlol,Buxoro,G'ijduvon\nYangi,Noma'lum viloyat,X\nNavro'z,Samarqand,Urgut\n".encode()
    client.post("/mahalla/admin/csv", data={"file": (io.BytesIO(csv_bytes), "m.csv")}, content_type="multipart/form-data")
    names = sorted(m.name for m in db.session.scalars(select(Mahalla)))
    assert names == ["Istiqlol", "Navro'z"]


def test_csv_bad_header(app):
    import pytest

    from app.services import ValidationError
    with pytest.raises(ValidationError):
        svc.import_csv(b"nomi,viloyat\nA,B\n")


def test_full_faol_flow_and_privacy(client, admin, user):
    m = mfy()
    faol = make_user(phone="+998935550101", name="Faol opa")
    login(client, phone="909998877")
    client.post(f"/mahalla/admin/{m.id}/faol", data={"phone": "935550101", "action": "assign"})
    assert faol.role == "mfy_admin" and faol.mahalla_id == m.id
    client.post("/kirish/chiqish")

    # name hidden until consent; phone never shown
    page = html.unescape(client.get(f"/mahalla/{m.id}").get_data(as_text=True))
    assert "Faol opa" not in page and "+998935550101" not in page

    login(client, phone="935550101")
    client.post("/mahalla/panel/profil", data={"public": "yes", "telegram_url": "https://t.me/faol_opa", "show_telegram": "yes"})
    client.post("/mahalla/panel", data={"title": "Bepul tikuvchilik kursi", "body": "Payshanba kuni MFYda bepul kurs boshlanadi."})
    client.post("/kirish/chiqish")
    page = html.unescape(client.get(f"/mahalla/{m.id}").get_data(as_text=True))
    assert "Faol opa" in page and "https://t.me/faol_opa" in page and "Bepul tikuvchilik kursi" in page
    assert "+998935550101" not in page

    # resident writes without sharing phone
    login(client)
    client.post(f"/mahalla/{m.id}/meniki")
    assert db.session.get(User, user.id).mahalla_id == m.id
    resp = client.post(f"/mahalla/{m.id}/xabar", data={"topic": "ish", "text": "Uydan ishlash bo'yicha maslahat kerak."})
    assert resp.status_code == 302
    client.post("/kirish/chiqish")

    login(client, phone="935550101")
    panel = html.unescape(client.get("/mahalla/panel").get_data(as_text=True))
    assert "Uydan ishlash" in panel and user.phone not in panel and "raqam ko'rsatilmagan" in panel
    msg = db.session.scalar(select(MahallaMessage))
    client.post(f"/mahalla/panel/xabar/{msg.id}/oqildi")
    assert msg.is_read
    client.post("/kirish/chiqish")

    # with consent the phone is shown to the faol
    login(client)
    client.post(f"/mahalla/{m.id}/xabar", data={"topic": "kurs", "text": "Kursga yozilmoqchiman, iltimos qo'ng'iroq qiling.", "share_phone": "yes"})
    client.post("/kirish/chiqish")
    login(client, phone="935550101")
    assert user.phone in client.get("/mahalla/panel").get_data(as_text=True)


def test_messages_private_to_own_faol(client, admin):
    m1, m2 = mfy(), mfy("Boshqa", "Buxoro", "Buxoro shahri")
    f1 = make_user(phone="+998935550201", role="mfy_admin")
    f1.mahalla_id = m1.id
    f2 = make_user(phone="+998935550202", role="mfy_admin")
    f2.mahalla_id = m2.id
    resident = make_user(phone="+998935550203")
    db.session.commit()
    svc.send_message(resident, m1, topic="ish", text="Faqat birinchi faol uchun xabar.", share_phone=False)
    login(client, phone="935550202")
    assert "Faqat birinchi faol" not in client.get("/mahalla/panel").get_data(as_text=True)
    msg = db.session.scalar(select(MahallaMessage))
    assert client.post(f"/mahalla/panel/xabar/{msg.id}/oqildi").status_code == 404


def test_cannot_message_without_faol(client, user):
    m = mfy()
    login(client)
    assert client.post(f"/mahalla/{m.id}/xabar", data={"topic": "ish", "text": "Salom, savolim bor edi."}).status_code == 400


def test_regular_user_has_no_panel(client, user):
    login(client)
    assert client.get("/mahalla/panel").status_code == 403


def test_expired_posts_hidden(app):
    from datetime import date, timedelta
    m = mfy()
    faol = make_user(phone="+998935550301", role="mfy_admin")
    db.session.add(MahallaPost(mahalla_id=m.id, author_id=faol.id, title="Eski", body="eski e'lon matni",
                               deadline=date.today() - timedelta(days=1)))
    db.session.add(MahallaPost(mahalla_id=m.id, author_id=faol.id, title="Yangi", body="yangi e'lon matni"))
    db.session.commit()
    assert [p.title for p in svc.visible_posts(m)] == ["Yangi"]


def test_assign_new_faol_demotes_previous(app):
    m = mfy()
    a, b = make_user(phone="+998935550401"), make_user(phone="+998935550402")
    svc.assign_faol(m, "935550401")
    svc.assign_faol(m, "935550402")
    assert a.role == "user" and b.role == "mfy_admin"


def test_district_list_covers_every_region():
    from app.services.auth import REGIONS
    from app.services.places import DISTRICTS
    assert set(DISTRICTS) == set(REGIONS)
    for region, names in DISTRICTS.items():
        assert names and len(names) == len(set(names)), region
        assert all(n.endswith((" tumani", " shahri")) for n in names), region


def test_canonical_district_matching():
    from app.services.places import canonical_district as c
    assert c("Samarqand", "Urgut") == "Urgut tumani"
    assert c("Samarqand", "urgut t.") == "Urgut tumani"
    assert c("Samarqand", "Samarqand sh.") == "Samarqand shahri"
    assert c("Samarqand", "Samarqand") is None  # city and district share the name
    assert c("Buxoro", "G‘ijduvon") == "G'ijduvon tumani"  # typographic apostrophe
    assert c("Buxoro", "Urgut") is None  # wrong region
    assert c("Noma'lum", "Urgut") is None


def test_search_shows_all_districts_of_region_even_without_mahallas(client):
    page = html.unescape(client.get("/mahalla/?hudud=Andijon&tanlash=1").get_data(as_text=True))
    assert "Asaka tumani" in page and "Xonobod shahri" in page
    assert "Urgut tumani" not in page.split('id="districts-data"')[0]


def test_search_filters_by_district(client):
    mfy("Navro'z", "Samarqand", "Urgut tumani")
    mfy("Bahor", "Samarqand", "Samarqand shahri")
    page = html.unescape(client.get("/mahalla/?hudud=Samarqand&tuman=Urgut+tumani&tanlash=1").get_data(as_text=True))
    assert "Navro'z" in page and "Bahor" not in page


def test_admin_rejects_district_from_other_region(client, admin):
    login(client, phone="909998877")
    resp = client.post("/mahalla/admin", data={"name": "Navro'z", "region": "Buxoro", "district": "Urgut tumani"})
    assert resp.status_code == 400
    assert db.session.scalar(select(Mahalla)) is None
    client.post("/mahalla/admin", data={"name": "Navro'z", "region": "Samarqand", "district": "Urgut"})
    assert db.session.scalar(select(Mahalla)).district == "Urgut tumani"


def test_csv_template_round_trip(client, admin):
    login(client, phone="909998877")
    resp = client.get("/mahalla/admin/namuna.csv")
    assert resp.status_code == 200 and resp.mimetype == "text/csv"
    text = resp.get_data(as_text=True).lstrip("﻿")
    lines = text.strip().splitlines()
    assert lines[0] == "name,region,district,phone,address" and len(lines) == 1 + 208
    # admin fills two names and uploads the whole file back: empty lines are skipped, not counted as errors
    filled = text.replace(",Samarqand,Urgut tumani", "Navro'z,Samarqand,Urgut tumani", 1)
    filled = filled.replace(",Andijon,Asaka tumani", "Bahor,Andijon,Asaka tumani", 1)
    stats = svc.import_csv(filled.encode())
    assert stats == {"added": 2, "skipped": 0, "invalid": 0}
    client.post("/kirish/chiqish")
    assert client.get("/mahalla/admin/namuna.csv").status_code in (302, 403)


def test_guide_follows_language_and_admin_edits(client, app):
    from app.content.rights_guide_ru import ARTICLES_RU, HOTLINES_RU
    from app.content import rights_guide as g
    from app.models import GuideArticle
    from app.services import guide as guide_svc
    assert set(ARTICLES_RU) == {a["slug"] for a in g.ARTICLES}
    assert set(HOTLINES_RU) == {h[0] for h in g.HOTLINES}
    guide_svc.seed_guide()
    url = "/mahalla/huquq/ayollar-tadbirkorligi-kreditlar"
    page = html.unescape(client.get(url).get_data(as_text=True))
    assert "imtiyozli kredit va subsidiya" in page and "Женское предпринимательство" not in page
    client.post("/til/ru")
    page = html.unescape(client.get(url).get_data(as_text=True))
    assert "Женское предпринимательство: льготные кредиты" in page and "oilakredit.uz" in page
    page = html.unescape(client.get("/mahalla/huquq").get_data(as_text=True))
    assert "Полезные номера" in page and "Налоговый комитет" in page and "Самозанятость или ИП" in page
    assert "Самозанятость" in html.unescape(client.get("/mahalla/huquq?q=самозан").get_data(as_text=True))
    # once the admin rewrites the Uzbek text, the outdated translation is no longer shown
    art = db.session.scalar(select(GuideArticle).where(GuideArticle.slug == "ayollar-tadbirkorligi-kreditlar"))
    art.title = "Kreditlar: yangilangan tartib"
    db.session.commit()
    page = html.unescape(client.get(url).get_data(as_text=True))
    assert "Kreditlar: yangilangan tartib" in page and "Женское предпринимательство" not in page


def test_admin_adds_and_edits_office_contacts(client, admin):
    login(client, phone="909998877")
    resp = client.post("/mahalla/admin", data={"name": "Navro'z", "region": "Samarqand", "district": "Urgut",
                                              "phone": "66 123 45 67", "address": "Urgut sh., Navro'z ko'chasi, 12"})
    assert resp.status_code == 302
    m = db.session.scalar(select(Mahalla))
    assert m.phone == "+998661234567" and m.address == "Urgut sh., Navro'z ko'chasi, 12"
    page = html.unescape(client.get(f"/mahalla/{m.id}").get_data(as_text=True))
    assert "Navro'z ko'chasi, 12" in page and 'href="tel:+998661234567"' in page and "+998 66 123 45 67" in page
    # bad phone is rejected with a message, old value kept
    client.post(f"/mahalla/admin/{m.id}/aloqa", data={"phone": "12345", "address": "Yangi manzil, 5"})
    assert db.session.get(Mahalla, m.id).phone == "+998661234567"
    # clearing both removes the contact block
    client.post(f"/mahalla/admin/{m.id}/aloqa", data={"phone": "", "address": ""})
    m = db.session.get(Mahalla, m.id)
    assert m.phone is None and m.address is None
    assert "tel:" not in client.get(f"/mahalla/{m.id}").get_data(as_text=True)
    # adding with an invalid phone fails the form
    assert client.post("/mahalla/admin", data={"name": "Bahor", "region": "Samarqand", "district": "Urgut",
                                               "phone": "abc"}).status_code == 400


def test_only_admin_edits_contacts(client, user):
    m = mfy()
    login(client)
    assert client.post(f"/mahalla/admin/{m.id}/aloqa", data={"phone": "66 123 45 67"}).status_code == 403
    assert db.session.get(Mahalla, m.id).phone is None


def test_csv_with_contacts(app):
    from app.services import mahalla as s
    raw = ("name,region,district,phone,address\n"
           "Navro'z,Samarqand,Urgut,66 123 45 67,\"Urgut sh., 12\"\n"
           "Bahor,Samarqand,Urgut,123,\n"
           "Istiqlol,Buxoro,G'ijduvon,,\n").encode()
    assert s.import_csv(raw) == {"added": 2, "skipped": 0, "invalid": 1}
    n = db.session.scalar(select(Mahalla).where(Mahalla.name == "Navro'z"))
    assert n.phone == "+998661234567" and n.address == "Urgut sh., 12"


def test_office_number_in_faol_field_explains_where_it_belongs(client, admin):
    m = mfy()
    login(client, phone="909998877")
    resp = client.post(f"/mahalla/admin/{m.id}/faol", data={"phone": "66 233 44 55", "action": "assign"}, follow_redirects=True)
    page = html.unescape(resp.get_data(as_text=True))
    assert "«Aloqa» ustuniga yozing" in page
    assert db.session.get(Mahalla, m.id).phone is None


def test_free_learning_platforms_article(client, app):
    from datetime import date
    from app.models import GuideArticle
    from app.services import guide as guide_svc
    guide_svc.seed_guide()
    a = db.session.scalar(select(GuideArticle).where(GuideArticle.slug == "uydan-bepul-oqish-platformalari"))
    assert a.category == "talim" and a.checked_on == date(2026, 12, 20)
    assert all(url.startswith("https://") for _, url in a.extra_sources)
    listing = html.unescape(client.get("/mahalla/huquq?bolim=talim").get_data(as_text=True))
    assert "Uydan turib bepul o'qish" in listing
    page = html.unescape(client.get("/mahalla/huquq/uydan-bepul-oqish-platformalari").get_data(as_text=True))
    for name in ("aileaders.uz", "Qizlar akademiyasi", "Ustoz AI", "Ibrat Farzandlari", "uz.khanacademy.org"):
        assert name in page, name
    assert "20.12.2026" in page
    client.post("/til/ru")
    page = html.unescape(client.get("/mahalla/huquq/uydan-bepul-oqish-platformalari").get_data(as_text=True))
    assert "Учиться бесплатно из дома" in page


def test_business_numbers_article(client, app):
    from app.models import GuideArticle
    from app.services import guide as guide_svc
    guide_svc.seed_guide()
    a = db.session.scalar(select(GuideArticle).where(GuideArticle.slug == "biznes-boshlash-kerakli-raqamlar"))
    assert a.category == "tadbirkorlik"
    page = html.unescape(client.get("/mahalla/huquq/biznes-boshlash-kerakli-raqamlar").get_data(as_text=True))
    for number in ("1242", "1198", "1100", "(71) 200-00-44", "1106", "(71) 200-06-00"):
        assert number in page, number
    # the useful numbers strip is on the guide page
    listing = html.unescape(client.get("/mahalla/huquq").get_data(as_text=True))
    assert "1242" in listing and "112" in listing and "1146" not in listing
