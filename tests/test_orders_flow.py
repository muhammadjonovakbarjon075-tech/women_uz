import html
from datetime import date, timedelta

from sqlalchemy import select

from app.extensions import db
from app.models import Craft, Lesson, LessonProgress, Order, OrderPhoto
from app.services import orders_ai

from .conftest import login, make_user
from .test_market import png
from .test_orders import VALID


def text(resp):
    return html.unescape(resp.get_data(as_text=True))


def post_order(client, **extra):
    return client.post("/buyurtmalar/yangi", data=dict(VALID, **extra), content_type="multipart/form-data")


def setup_pair(client):
    author = make_user()
    worker = make_user(phone="+998905556677", name="Dilnoza")
    login(client)
    post_order(client)
    order = db.session.scalar(select(Order))
    client.post("/kirish/chiqish")
    login(client, phone="905556677")
    client.post(f"/buyurtmalar/{order.id}/ariza", data={"message": "Men tikib beraman, tajribam bor."})
    client.post("/kirish/chiqish")
    return author, worker, order


def test_photos_are_reencoded_and_limited(client, user):
    login(client)
    post_order(client, photos=[(png(exif=True), "a.jpg"), (png(), "b.png")])
    order = db.session.scalar(select(Order))
    assert len(order.photos) == 2 and b"SecretCamera" not in order.photos[0].webp
    page = text(client.get(f"/buyurtmalar/{order.id}"))
    assert f"/buyurtmalar/rasm/{order.photos[0].id}.webp" in page and "Xavfsiz kelishish uchun" in page
    assert client.get(f"/buyurtmalar/rasm/{order.photos[0].id}.webp").mimetype == "image/webp"
    resp = post_order(client, photos=[(png(), f"{i}.png") for i in range(4)])
    assert resp.status_code == 400 and "Ko'pi bilan 3 ta rasm" in text(resp)


def test_choose_done_history_and_phones(client):
    author, worker, order = setup_pair(client)
    app_id = order.applications[0].id
    # the worker cannot choose
    login(client, phone="905556677")
    assert client.post(f"/buyurtmalar/{order.id}/tanlash", data={"application": app_id}).status_code == 403
    assert author.phone not in text(client.get(f"/buyurtmalar/{order.id}"))
    client.post("/kirish/chiqish")
    login(client)
    client.post(f"/buyurtmalar/{order.id}/tanlash", data={"application": app_id})
    order = db.session.get(Order, order.id)
    assert order.status == "agreed" and order.chosen_id == worker.id
    assert "maktab formasi" not in text(client.get("/buyurtmalar/"))  # off the board
    client.post("/kirish/chiqish")
    login(client, phone="905556677")
    page = text(client.get(f"/buyurtmalar/{order.id}"))
    assert "Buyurtma tarixi" in page and author.phone in page and "Ijrochi tanlandi" in page
    client.post("/kirish/chiqish")
    login(client)
    client.post(f"/buyurtmalar/{order.id}/bajarildi")
    assert db.session.get(Order, order.id).status == "done"
    assert [e.kind for e in db.session.get(Order, order.id).events] == ["created", "chosen", "done"]
    # strangers see no history and no phones
    client.post("/kirish/chiqish")
    page = text(client.get(f"/buyurtmalar/{order.id}"))
    assert "Buyurtma tarixi" not in page and author.phone not in page and worker.phone not in page


def test_unchoose_returns_to_board(client):
    author, worker, order = setup_pair(client)
    login(client)
    client.post(f"/buyurtmalar/{order.id}/bajarildi")   # not agreed yet: refused with a message
    assert db.session.get(Order, order.id).status == "open"
    client.post(f"/buyurtmalar/{order.id}/tanlash", data={"application": order.applications[0].id})
    client.post(f"/buyurtmalar/{order.id}/qaytarish")
    order = db.session.get(Order, order.id)
    assert order.status == "open" and order.chosen_id is None
    assert "maktab formasi" in text(client.get("/buyurtmalar/"))


def test_filters_by_budget_and_deadline(client, user):
    login(client)
    post_order(client, title="Arzon buyurtma ish", budget="200000", deadline=(date.today() + timedelta(days=3)).isoformat())
    post_order(client, title="Qimmat buyurtma ish", budget="5000000", deadline=(date.today() + timedelta(days=40)).isoformat())
    page = text(client.get("/buyurtmalar/?dan=1000000"))
    assert "Qimmat buyurtma" in page and "Arzon buyurtma" not in page
    page = text(client.get(f"/buyurtmalar/?muddat={(date.today() + timedelta(days=7)).isoformat()}"))
    assert "Arzon buyurtma" in page and "Qimmat buyurtma" not in page


def test_matching_orders_for_studied_crafts_and_region(client):
    author = make_user()
    worker = make_user(phone="+998905556677", name="Dilnoza")
    worker.region = "Samarqand"
    craft = Craft(slug="tikuvchilik", name="Tikuvchilik", description="x", position=1)
    db.session.add(craft)
    db.session.commit()
    lesson = Lesson(craft_id=craft.id, title="1-dars", theory="t", task="t", status="approved", youtube_id="abcdefghijk")
    db.session.add(lesson)
    db.session.commit()
    login(client)
    post_order(client)                                     # tikuvchilik, Samarqand
    post_order(client, title="Tort pishirish kerak", category="pazandalik")
    post_order(client, title="Toshkentda tikuv ishi", region="Toshkent shahri")
    client.post("/kirish/chiqish")
    login(client, phone="905556677")
    assert "o'qigan kasblaringiz" in text(client.get("/buyurtmalar/"))
    db.session.add(LessonProgress(user_id=worker.id, lesson_id=lesson.id, score=3, total=3))
    db.session.commit()
    page = text(client.get("/"))
    assert "Sizga mos buyurtmalar" in page and '<span class="menu-count">1</span>' in page
    page = text(client.get("/buyurtmalar/mos"))
    assert "maktab formasi" in page and "Tort pishirish" not in page and "Toshkentda" not in page and "Yangi" in page
    assert '<span class="menu-count">' not in text(client.get("/"))   # seen
    client.post("/kirish/chiqish")
    login(client)   # the author studied nothing yet
    assert "kamida bitta kasb" in text(client.get("/buyurtmalar/mos"))


def test_ai_helper_hidden_without_key_and_returns_draft(client, user, monkeypatch):
    login(client)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert "AI bilan aniqroq yozish" not in text(client.get("/buyurtmalar/yangi"))
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    assert "AI bilan aniqroq yozish" in text(client.get("/buyurtmalar/yangi"))
    monkeypatch.setattr(orders_ai, "improve", lambda title, d, c: "10 ta forma.\n[aniqlang: o'lchamlar]")
    r = client.post("/buyurtmalar/ai-tavsif", data={"title": "Forma", "description": "forma kerak", "category": "tikuvchilik"})
    assert r.get_json() == {"description": "10 ta forma.\n[aniqlang: o'lchamlar]"}
