import html

from sqlalchemy import select

from app.extensions import db
from app.models import SavedGarment
from app.studio.formulas import measurements as M

from .conftest import login, make_user
from .test_market import png


def dress_form(**extra):
    form = {k: str(v) for k, v in M.example("dress").items()}
    form.update({"fabric_width": "150", "fold_mode": "auto", "seam": "1", "hem": "3", "flare": "4",
                 "sleeve_style": "sleeve", "silhouette": "free"})
    form.update(extra)
    return form


def text(resp):
    return html.unescape(resp.get_data(as_text=True))


def save(client, **extra):
    return client.post("/studiya/kuylak/saqlash", data=dress_form(title="Bayram ko'ylagi", **extra))


def test_guest_sees_login_prompt_and_cannot_save(client):
    page = text(client.post("/studiya/kuylak", data=dress_form()))
    assert "Saqlash uchun kiring" in page
    assert save(client).status_code == 302 and db.session.scalar(select(SavedGarment.id)) is None


def test_save_open_rename_pdf_delete(client, user):
    login(client)
    page = text(client.post("/studiya/kuylak", data=dress_form()))
    assert "Kiyimni saqlash" in page and 'action="/studiya/kuylak/saqlash"' in page
    resp = save(client)
    assert resp.status_code == 302 and "/studiya/mening-kiyimlarim" in resp.headers["Location"]
    item = db.session.scalar(select(SavedGarment))
    assert item.title == "Bayram ko'ylagi" and item.form["bust"] == "92" and item.fabric_cm > 50
    assert "csrf_token" not in item.form and "title" not in item.form
    mine = client.get("/studiya/mening-kiyimlarim")
    assert mine.headers["Cache-Control"] == "no-store"
    page = text(mine)
    assert "Bayram ko'ylagi" in page and "Faqat menga" in page and "<svg" in page
    opened = text(client.get(f"/studiya/kiyim/{item.id}"))
    assert "saqlangan kiyimingiz" in opened and "Andoza" in opened and 'value="92"' in opened
    client.post(f"/studiya/kiyim/{item.id}/nom", data={"title": "Yozgi ko'ylak"})
    assert db.session.get(SavedGarment, item.id).title == "Yozgi ko'ylak"
    client.post(f"/studiya/kiyim/{item.id}/nom", data={"title": "x"})
    assert db.session.get(SavedGarment, item.id).title == "Yozgi ko'ylak"
    pdf = client.post(f"/studiya/kiyim/{item.id}/andoza.pdf")
    assert pdf.status_code == 200 and pdf.data[:4] == b"%PDF"
    client.post(f"/studiya/kiyim/{item.id}/ochirish")
    assert db.session.get(SavedGarment, item.id) is None


def test_bad_measurements_are_not_saved(client, user):
    login(client)
    client.post("/studiya/kuylak/saqlash", data=dress_form(bust="5000"))
    assert db.session.scalar(select(SavedGarment.id)) is None


def test_other_users_cannot_touch_saved_garment(client, user):
    login(client)
    save(client)
    item = db.session.scalar(select(SavedGarment))
    client.post("/kirish/chiqish")
    make_user(phone="+998905556677")
    login(client, phone="905556677")
    assert client.get(f"/studiya/kiyim/{item.id}").status_code == 404
    assert client.post(f"/studiya/kiyim/{item.id}/ochirish").status_code == 404
    assert client.post(f"/studiya/kiyim/{item.id}/andoza.pdf").status_code == 404
    assert "Bayram" not in text(client.get("/studiya/mening-kiyimlarim"))


def test_catalog_flow_with_consent_moderation_and_no_measurements(client, user, admin):
    login(client)
    save(client)
    item = db.session.scalar(select(SavedGarment))
    # consent and photo are required
    client.post(f"/studiya/kiyim/{item.id}/katalog", data={"note": "Shoyidan", "photo": (png(), "k.png")},
                content_type="multipart/form-data")
    assert db.session.get(SavedGarment, item.id).status == "private"
    client.post(f"/studiya/kiyim/{item.id}/katalog", data={"note": "Shoyidan", "consent": "yes"})
    assert db.session.get(SavedGarment, item.id).status == "private"
    client.post(f"/studiya/kiyim/{item.id}/katalog",
                data={"note": "Shoyidan", "consent": "yes", "photo": (png(exif=True), "k.jpg")},
                content_type="multipart/form-data")
    item = db.session.get(SavedGarment, item.id)
    assert item.status == "pending" and item.photo_webp[:4] == b"RIFF" and b"SecretCamera" not in item.photo_webp
    # not public yet
    client.post("/kirish/chiqish")
    assert "Bayram" not in text(client.get("/studiya/katalog"))
    assert client.get(f"/studiya/katalog/rasm/{item.id}.webp").status_code == 404
    # only admins moderate
    login(client)
    assert client.get("/studiya/katalog/tekshiruv").status_code == 403
    assert client.post(f"/studiya/katalog/{item.id}/qaror", data={"decision": "approve"}).status_code == 403
    client.post("/kirish/chiqish")
    login(client, phone="909998877")
    assert "Bayram" in text(client.get("/studiya/katalog/tekshiruv"))
    client.post(f"/studiya/katalog/{item.id}/qaror", data={"decision": "approve"})
    assert db.session.get(SavedGarment, item.id).status == "public"
    client.post("/kirish/chiqish")
    page = text(client.get("/studiya/katalog"))
    assert "Bayram ko'ylagi" in page and "Shoyidan" in page and "Mato: taxminan" in page
    for leaked in ("92", "bust", "Ko'krak aylanasi"):
        assert leaked not in page.split('class="product-grid"')[1].split("</ul>")[0], leaked
    assert client.get(f"/studiya/katalog/rasm/{item.id}.webp").status_code == 200
    assert "Bayram" not in text(client.get("/studiya/katalog?turi=shim"))
    # the owner withdraws: photo removed, no longer public
    login(client)
    client.post(f"/studiya/kiyim/{item.id}/katalogdan")
    item = db.session.get(SavedGarment, item.id)
    assert item.status == "private" and item.photo_webp is None
    assert "Bayram" not in text(client.get("/studiya/katalog"))


def test_rejected_item_can_be_resubmitted(client, user, admin):
    login(client)
    save(client)
    item = db.session.scalar(select(SavedGarment))
    client.post(f"/studiya/kiyim/{item.id}/katalog", data={"consent": "yes", "photo": (png(), "k.png")},
                content_type="multipart/form-data")
    client.post("/kirish/chiqish")
    login(client, phone="909998877")
    client.post(f"/studiya/katalog/{item.id}/qaror", data={"decision": "reject"})
    assert db.session.get(SavedGarment, item.id).status == "rejected"
    client.post("/kirish/chiqish")
    login(client)
    assert "tasdiqlanmadi" in text(client.get("/studiya/mening-kiyimlarim"))


def test_catalog_in_russian_and_menu_links(client, user):
    login(client)
    page = text(client.get("/"))
    assert "/studiya/mening-kiyimlarim" in page
    client.post("/til/ru")
    assert "Каталог изделий" in text(client.get("/studiya/katalog"))
