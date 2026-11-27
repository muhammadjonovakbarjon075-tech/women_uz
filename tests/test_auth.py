import html

import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import User
from app.services.auth import normalize_phone

from .conftest import login


@pytest.mark.parametrize("raw,expected", [
    ("90 123 45 67", "+998901234567"),
    ("+998 (90) 123-45-67", "+998901234567"),
    ("998901234567", "+998901234567"),
    ("12345", None),
    ("+7 900 123 45 67", None),
    ("", None),
])
def test_normalize_phone(raw, expected):
    assert normalize_phone(raw) == expected


def _register(client, **over):
    data = {"name": "Dilnoza", "phone": "93 555 11 22", "password": "xavfsiz123",
            "password2": "xavfsiz123", "region": "Samarqand", "consent": "yes"}
    data.update(over)
    return client.post("/kirish/royxat", data=data)


def test_register_success_hashes_password(client, app):
    resp = _register(client)
    assert resp.status_code == 302
    user = db.session.scalar(select(User).where(User.phone == "+998935551122"))
    assert user is not None
    assert user.role == "user"
    assert user.password_hash != "xavfsiz123"
    assert user.check_password("xavfsiz123")


def test_register_requires_consent(client):
    resp = _register(client, consent="")
    assert resp.status_code == 400
    assert "roziligingiz kerak".encode() in resp.data


def test_register_validates_fields(client):
    resp = _register(client, name="A", phone="123", password="short", password2="short", region="Mars")
    assert resp.status_code == 400
    body = resp.data.decode()
    assert "Ismni" in body and "Telefon raqamni" in body and "Parol 8" in body


def test_register_duplicate_phone(client, user):
    resp = _register(client, phone="90 111 22 33")
    assert resp.status_code == 400
    assert "hisob ochilgan".encode() in resp.data


def test_register_cannot_set_role(client):
    _register(client, role="admin")
    user = db.session.scalar(select(User).where(User.phone == "+998935551122"))
    assert user.role == "user"


def test_login_and_logout(client, user):
    resp = login(client)
    assert resp.status_code == 302
    assert b"Chiqish" in client.get("/").data
    client.post("/kirish/chiqish")
    assert b"Chiqish" not in client.get("/").data


def test_login_wrong_password_generic_message(client, user):
    resp = login(client, password="notogri99")
    assert resp.status_code == 401
    assert "noto'g'ri" in html.unescape(resp.get_data(as_text=True))


def test_login_next_param_is_local_only(client, user):
    resp = client.post("/kirish/?next=https://evil.example", data={"phone": "901112233", "password": "parol1234"})
    assert resp.headers["Location"] == "/"


def test_admin_requires_role(client, user):
    assert client.get("/admin/").status_code == 302  # anonymous -> login
    login(client)
    assert client.get("/admin/").status_code == 403


def test_admin_can_change_role(client, admin, user):
    login(client, phone="909998877")
    assert client.get("/admin/").status_code == 200
    resp = client.post(f"/admin/foydalanuvchi/{user.id}/rol", data={"role": "usta"})
    assert resp.status_code == 302
    assert db.session.get(User, user.id).role == "usta"
    assert client.post(f"/admin/foydalanuvchi/{user.id}/rol", data={"role": "king"}).status_code == 400


def test_csrf_enforced_when_enabled(app):
    app.config["WTF_CSRF_ENABLED"] = True
    c = app.test_client()
    resp = c.post("/kirish/", data={"phone": "901112233", "password": "x"})
    assert resp.status_code == 400
