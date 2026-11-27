from app.extensions import db
from app.models import Order
from app.services import telegram as tg

from .conftest import make_user


def test_webhook_hidden_without_secret(client, monkeypatch):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    assert client.post("/telegram/webhook", json={}).status_code == 404


def test_webhook_rejects_wrong_secret(client, monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", "s3cret")
    assert client.post("/telegram/webhook", json={}, headers={"X-Telegram-Bot-Api-Secret-Token": "nope"}).status_code == 404


def test_webhook_replies(client, monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", "s3cret")
    sent = []
    monkeypatch.setattr(tg, "call", lambda method, payload: sent.append((method, payload)) or {"ok": True})
    upd = {"message": {"chat": {"id": 42}, "text": "/start"}}
    resp = client.post("/telegram/webhook", json=upd, headers={"X-Telegram-Bot-Api-Secret-Token": "s3cret"})
    assert resp.status_code == 200 and sent[0][0] == "sendMessage" and sent[0][1]["chat_id"] == 42
    assert "/akademiya" in sent[0][1]["text"]


def test_webhook_survives_send_failure(client, monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", "s3cret")

    def boom(method, payload):
        raise ConnectionError("down")

    monkeypatch.setattr(tg, "call", boom)
    resp = client.post("/telegram/webhook", json={"message": {"chat": {"id": 1}, "text": "/start"}},
                       headers={"X-Telegram-Bot-Api-Secret-Token": "s3cret"})
    assert resp.status_code == 200


def test_reply_commands(app, monkeypatch):
    monkeypatch.setenv("SITE_URL", "https://women.uz")
    assert "ochiq buyurtma yo'q" in tg.reply_for("/buyurtmalar")
    u = make_user()
    db.session.add(Order(title="Forma tikish", description="x" * 30, category="tikuvchilik", region="Samarqand", author=u))
    db.session.commit()
    assert "Forma tikish (Samarqand) — https://women.uz/buyurtmalar/" in tg.reply_for("/buyurtmalar@WomenUzBot")
    assert "amaldagi imkoniyat yo'q" in tg.reply_for("/imkoniyatlar")
    assert "Assalomu alaykum" in tg.reply_for("salom")


def test_non_text_updates_ignored():
    assert tg.handle_update({"message": {"chat": {"id": 1}, "photo": []}}, send=lambda *a: None) is False
