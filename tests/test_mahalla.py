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
