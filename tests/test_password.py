import re

from app.extensions import db
from app.models import User

from .conftest import login, make_user


def _reset(client, admin, user):
    login(client, phone="909998877")
    resp = client.post(f"/admin/foydalanuvchi/{user.id}/parol")
    assert resp.status_code == 200
    assert resp.headers["Cache-Control"] == "no-store"
    return re.search(r"<code>([a-z0-9]{10})</code>", resp.data.decode()).group(1)


def test_admin_reset_gives_temp_password_and_forces_change(app, client, admin, user):
    temp = _reset(client, admin, user)
    client.post("/kirish/chiqish")
    assert login(client, password="parol1234").status_code == 401  # old password no longer works
    assert login(client, password=temp).status_code == 302
    # every page sends her to the password form until she changes it
    resp = client.get("/akademiya/")
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/kirish/parol")
    resp = client.post("/kirish/parol", data={"current": temp, "password": "yangiparol9", "password2": "yangiparol9"})
    assert resp.status_code == 302
    assert client.get("/akademiya/").status_code == 200
    u = db.session.get(User, user.id)
    assert u.must_change_password is False and u.check_password("yangiparol9")


def test_reset_logs_out_other_devices(app, admin, user):
    from flask import g

    phone_client = app.test_client()
    login(phone_client)
    assert phone_client.get("/kirish/parol").status_code == 200
    g.pop("_login_user", None)  # the test keeps one app context open; real requests never share it
    _reset(app.test_client(), admin, user)
    g.pop("_login_user", None)
    resp = phone_client.get("/kirish/parol")
    assert resp.status_code == 302 and "/kirish/" in resp.headers["Location"]


def test_only_admin_can_reset(client, user):
    other = make_user(phone="+998901234500", name="Zarina")
    login(client)
    assert client.post(f"/admin/foydalanuvchi/{other.id}/parol").status_code == 403


def test_change_password_validation(client, user):
    login(client)
    resp = client.post("/kirish/parol", data={"current": "xato", "password": "a", "password2": "b"})
    assert resp.status_code == 400
    body = resp.data.decode()
    assert "Hozirgi parol noto" in body
    resp = client.post("/kirish/parol", data={"current": "parol1234", "password": "parol1234", "password2": "parol1234"})
    assert resp.status_code == 400


def test_admin_user_search(client, admin, user):
    make_user(phone="+998935550011", name="Dilnoza")
    login(client, phone="909998877")
    body = client.get("/admin/?q=Dilnoza").data.decode()
    assert "Dilnoza" in body and "Malika" not in body
    body = client.get("/admin/?q=901112233").data.decode()
    assert "Malika" in body and "Dilnoza" not in body


def test_ensure_admin_from_env(app, monkeypatch):
    runner = app.test_cli_runner()
    assert "o'tkazib" in runner.invoke(args=["ensure-admin"]).output
    monkeypatch.setenv("ADMIN_PHONE", "90 555 44 33")
    monkeypatch.setenv("ADMIN_PASSWORD", "boshparol99")
    assert "yaratildi" in runner.invoke(args=["ensure-admin"]).output
    u = db.session.scalar(db.select(User).where(User.phone == "+998905554433"))
    assert u.role == "admin" and u.check_password("boshparol99")
    u.set_password("ozgartirildi1")
    db.session.commit()
    monkeypatch.setenv("ADMIN_PASSWORD", "boshqaparol1")
    assert "allaqachon" in runner.invoke(args=["ensure-admin"]).output
    assert u.check_password("ozgartirildi1")  # never overwritten on restart
