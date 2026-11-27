"""Telegram bot via webhook: runs inside the web service (no separate worker needed).

Telegram POSTs updates to /telegram/webhook. Every request must carry the secret header
X-Telegram-Bot-Api-Secret-Token equal to TELEGRAM_WEBHOOK_SECRET (set when registering the webhook).
The bot uses the same service layer as the website.
"""
from __future__ import annotations

import os

import requests

from .academy import list_crafts
from .opportunities import public_list
from .orders import list_open_orders

API = "https://api.telegram.org/bot{token}/{method}"
TIMEOUT = 10


def token() -> str:
    return os.environ.get("TELEGRAM_BOT_TOKEN", "")


def secret() -> str:
    return os.environ.get("TELEGRAM_WEBHOOK_SECRET", "")


def site_url() -> str:
    return os.environ.get("SITE_URL", "").rstrip("/")


def call(method: str, payload: dict) -> dict:
    resp = requests.post(API.format(token=token(), method=method), json=payload, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def reply_for(text: str) -> str:
    """Build the reply text for a message. Pure function: easy to test."""
    cmd = (text or "").strip().split()[0].split("@")[0].lower() if (text or "").strip() else ""
    base = site_url()
    if cmd == "/buyurtmalar":
        items = list_open_orders(limit=5)
        if not items:
            return "Hozircha ochiq buyurtma yo'q."
        return "So'nggi buyurtmalar:\n" + "\n".join(f"• {o.title} ({o.region}) — {base}/buyurtmalar/{o.id}" for o in items)
    if cmd == "/imkoniyatlar":
        items = public_list(limit=5)
        if not items:
            return "Hozircha amaldagi imkoniyat yo'q."
        lines = []
        for o in items:
            dl = f", muddat {o.deadline.strftime('%d.%m.%Y')}" if o.deadline else ""
            lines.append(f"• {o.title}{dl} — {base}/imkoniyatlar/{o.id}")
        return "Grantlar, kurslar va tanlovlar:\n" + "\n".join(lines)
    if cmd == "/akademiya":
        crafts = list_crafts()
        return "Akademiya kasblari:\n" + "\n".join(f"• {c.name} — {base}/akademiya/{c.slug}" for c in crafts)
    return ("Assalomu alaykum! Women UZ botiga xush kelibsiz.\n\n"
            "/akademiya — kasb o'rganish darslari\n"
            "/buyurtmalar — uyda bajariladigan buyurtmalar\n"
            "/imkoniyatlar — grantlar, kurslar, tanlovlar\n"
            f"\nSayt: {base}/")


def handle_update(update: dict, *, send=None) -> bool:
    """Reply to a text message. Returns True if a reply was sent. `send(chat_id, text)` is injectable."""
    message = update.get("message") or {}
    chat = message.get("chat") or {}
    text = message.get("text")
    if not chat.get("id") or not isinstance(text, str):
        return False
    reply = reply_for(text[:200])
    if send is None:
        call("sendMessage", {"chat_id": chat["id"], "text": reply, "disable_web_page_preview": True})
    else:
        send(chat["id"], reply)
    return True


def set_webhook() -> dict:
    return call("setWebhook", {"url": f"{site_url()}/telegram/webhook", "secret_token": secret(),
                               "allowed_updates": ["message"], "drop_pending_updates": True})
