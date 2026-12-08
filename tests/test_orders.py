import html
from datetime import date, timedelta

from app.extensions import db
from app.models import Application, Order

from .conftest import login, make_user

VALID = {
    "title": "10 ta maktab formasi tikish",
    "description": "Qizlar uchun 10 ta maktab formasi kerak, o'lchamlar keyin beriladi.",
    "category": "tikuvchilik",
    "region": "Samarqand",
    "budget": "1 500 000",
    "deadline": "",
}


def test_create_requires_login(client):
    resp = client.get("/buyurtmalar/yangi")
    assert resp.status_code == 302
    assert "/kirish/" in resp.headers["Location"]


def test_create_order(client, user):
    login(client)
    resp = client.post("/buyurtmalar/yangi", data=VALID)
    assert resp.status_code == 302
    order = db.session.scalars(db.select(Order)).one()
    assert order.budget == 1_500_000
    assert order.status == "open"
    page = html.unescape(client.get("/buyurtmalar/").data.decode())
    assert "maktab formasi" in page
    assert "1 500 000 so'm" in page


def test_create_order_validation(client, user):
    login(client)
    bad = dict(VALID, title="abc", description="qisqa", category="x", budget="-5",
               deadline=(date.today() - timedelta(days=1)).isoformat())
    resp = client.post("/buyurtmalar/yangi", data=bad)
    assert resp.status_code == 400
    assert db.session.scalars(db.select(Order)).first() is None


def test_xss_is_escaped(client, user):
    login(client)
    client.post("/buyurtmalar/yangi", data=dict(VALID, title="<script>alert(1)</script> tikish"))
    order = db.session.scalars(db.select(Order)).one()
    body = client.get(f"/buyurtmalar/{order.id}").data.decode()
    assert "<script>alert(1)</script>" not in body
    assert "&lt;script&gt;" in body


def test_apply_flow_and_phone_visibility(client, user):
    login(client)
    client.post("/buyurtmalar/yangi", data=VALID)
    order = db.session.scalars(db.select(Order)).one()
    client.post("/kirish/chiqish")

    worker = make_user(phone="+998933334455", name="Gulnora")
    login(client, phone="933334455")
    # owner phone is never shown on the public page
    assert "+998901112233" not in client.get(f"/buyurtmalar/{order.id}").data.decode()
    resp = client.post(f"/buyurtmalar/{order.id}/ariza", data={"message": "5 yillik tajribam bor, 1 haftada tikaman."})
    assert resp.status_code == 302
    # second application rejected
    resp = client.post(f"/buyurtmalar/{order.id}/ariza", data={"message": "Yana bir marta yozyapman."})
    assert resp.status_code == 400
    assert db.session.scalars(db.select(Application)).all().__len__() == 1
    client.post("/kirish/chiqish")

    # owner sees the applicant's phone
    login(client)
    body = client.get(f"/buyurtmalar/{order.id}").data.decode()
    assert worker.phone in body


def test_cannot_apply_to_own_order(client, user):
    login(client)
    client.post("/buyurtmalar/yangi", data=VALID)
    order = db.session.scalars(db.select(Order)).one()
    resp = client.post(f"/buyurtmalar/{order.id}/ariza", data={"message": "O'zimga ariza beraman."})
    assert resp.status_code == 400


def test_only_owner_can_close(client, user):
    login(client)
    client.post("/buyurtmalar/yangi", data=VALID)
    order = db.session.scalars(db.select(Order)).one()
    client.post("/kirish/chiqish")
    make_user(phone="+998933334455")
    login(client, phone="933334455")
    assert client.post(f"/buyurtmalar/{order.id}/yopish").status_code == 403
    client.post("/kirish/chiqish")
    login(client)
    assert client.post(f"/buyurtmalar/{order.id}/yopish").status_code == 302
    assert db.session.get(Order, order.id).status == "closed"
    assert "maktab formasi" not in client.get("/buyurtmalar/").data.decode()


def test_filters(client, user):
    login(client)
    client.post("/buyurtmalar/yangi", data=VALID)
    client.post("/buyurtmalar/yangi", data=dict(VALID, title="Tort pishirish 3 kg", category="pazandalik", region="Buxoro"))
    page = client.get("/buyurtmalar/?turi=pazandalik").data.decode()
    assert "Tort pishirish" in page and "maktab formasi" not in page
    page = client.get("/buyurtmalar/?hudud=Samarqand").data.decode()
    assert "maktab formasi" in page and "Tort pishirish" not in page


def test_admin_cannot_see_applications_but_can_close_spam(client, user):
    login(client)
    client.post("/buyurtmalar/yangi", data=VALID)
    order = db.session.scalars(db.select(Order)).one()
    client.post("/kirish/chiqish")
    worker = make_user(phone="+998933334455", name="Gulnora")
    login(client, phone="933334455")
    client.post(f"/buyurtmalar/{order.id}/ariza", data={"message": "5 yillik tajribam bor, 1 haftada tikaman."})
    client.post("/kirish/chiqish")

    make_user(phone="+998909998877", role="admin", name="Admin")
    login(client, phone="909998877")
    body = html.unescape(client.get(f"/buyurtmalar/{order.id}").data.decode())
    assert worker.phone not in body and "Gulnora" not in body
    assert "spam yoki firibgarlik" in body
    assert client.post(f"/buyurtmalar/{order.id}/yopish").status_code == 302
    assert db.session.get(Order, order.id).status == "closed"
