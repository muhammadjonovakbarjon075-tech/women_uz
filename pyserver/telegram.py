"""Telegram bot — BEPUL: raqamni tasdiqlash (SMS o'rniga) va bildirishnomalar.

Sozlash: @BotFather da bot yarating -> TELEGRAM_BOT_TOKEN va TELEGRAM_BOT_USERNAME.
Webhook shart emas: long polling ishlatiladi (oddiy kompyuter yoki bepul hostingda ham ishlaydi).

Kirish oqimi:
 1) Sayt /api/auth/telegram/start -> bir martalik "nonce" va t.me/<bot>?start=<nonce> havolasi
 2) Foydalanuvchi botda /start bosadi -> bot "Raqamni ulashish" tugmasini ko'rsatadi
 3) Telegram kontaktni yuboradi. contact.user_id == from.id bo'lsa, raqam haqiqatan shu odamniki
 4) Sayt /api/auth/telegram/poll orqali tasdiqlanganini ko'radi va sessiya ochadi
"""
import html
import os
import threading
import time

import requests


def _api(method):
    # TELEGRAM_API_BASE — faqat testlar uchun (soxta Telegram serveri)
    base = os.environ.get("TELEGRAM_API_BASE") or "https://api.telegram.org"
    return f"{base}/bot{os.environ.get('TELEGRAM_BOT_TOKEN', '')}/{method}"


def telegram_configured():
    return bool(os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_BOT_USERNAME"))


def bot_username():
    u = os.environ.get("TELEGRAM_BOT_USERNAME")
    return u.lstrip("@") if u else None


def _call(method, body):
    r = requests.post(_api(method), json=body, timeout=40 if method == "getUpdates" else 10)
    try:
        data = r.json()
    except ValueError:
        data = {}
    if not data.get("ok"):
        raise RuntimeError(f"telegram {method}: {data.get('description', r.status_code)}")
    return data["result"]


def tg_send(chat_id, text, **extra):
    try:
        return _call("sendMessage", {"chat_id": chat_id, "text": text, "parse_mode": "HTML", **extra})
    except Exception as e:  # noqa: BLE001 — bildirishnoma yuborilmasa server ishlashda davom etadi
        print("telegram:", e)
        return None


def tg_escape(s):
    return html.escape(str(s), quote=False)


TXT = {
    "uz": {
        "welcome": "🌸 <b>MIRRA</b>ga xush kelibsiz!\n\nKirishni tasdiqlash uchun pastdagi tugma orqali telefon raqamingizni ulashing.",
        "share": "📱 Raqamni ulashish",
        "info": lambda url: f"🌸 Bu <b>MIRRA</b> boti. Kirish uchun saytdagi «Telegram orqali kirish» tugmasini bosing:\n{url}/#chat",
        "own": "⚠️ Iltimos, tugma orqali <b>o'z</b> raqamingizni ulashing.",
        "expired": "Kirish havolasi eskirgan. Saytda «Telegram orqali kirish» tugmasini qayta bosing.",
        "ok": "✅ Raqam tasdiqlandi! Saytga qayting — siz avtomatik kirasiz.\n\nYangi xabarlar haqida shu yerda xabar beraman.",
        "notMaster": "⚠️ Bu raqam ustalar ro'yxatida yo'q. Salon administratoriga murojaat qiling yoki saytda «Men mijozman»ni tanlang.",
    },
    "ru": {
        "welcome": "🌸 Добро пожаловать в <b>MIRRA</b>!\n\nЧтобы подтвердить вход, поделитесь номером телефона кнопкой ниже.",
        "share": "📱 Поделиться номером",
        "info": lambda url: f"🌸 Это бот <b>MIRRA</b>. Чтобы войти, нажмите «Войти через Telegram» на сайте:\n{url}/#chat",
        "own": "⚠️ Пожалуйста, поделитесь <b>своим</b> номером через кнопку.",
        "expired": "Ссылка для входа устарела. Нажмите «Войти через Telegram» на сайте ещё раз.",
        "ok": "✅ Номер подтверждён! Вернитесь на сайт — вход выполнится автоматически.\n\nЗдесь я буду сообщать о новых сообщениях.",
        "notMaster": "⚠️ Этого номера нет в списке мастеров. Обратитесь к администратору салона или выберите на сайте «Я клиент».",
    },
}


def start_bot(db, norm_phone, public_url):
    """Long polling'ni fon oqimida ishga tushiradi. To'xtatish funksiyasini qaytaradi."""
    if not telegram_configured():
        return lambda: None
    stop = threading.Event()

    def handle(u):
        m = u.get("message") or {}
        chat = m.get("chat")
        if not chat:
            return
        chat_id = chat["id"]
        frm = m.get("from") or {}
        T = TXT["ru"] if str(frm.get("language_code") or "").startswith("ru") else TXT["uz"]
        text = m.get("text")

        if isinstance(text, str) and text.startswith("/start"):
            parts = text.split(" ")
            nonce = parts[1].strip() if len(parts) > 1 else ""
            if nonce and db.nonce_get(nonce):
                db.nonce_bind_chat(nonce, chat_id)
                tg_send(chat_id, T["welcome"], reply_markup={
                    "keyboard": [[{"text": T["share"], "request_contact": True}]], "resize_keyboard": True, "one_time_keyboard": True})
            else:
                tg_send(chat_id, T["info"](public_url))
            return

        contact = m.get("contact")
        if contact:
            # Faqat o'z raqamini ulashganini qabul qilamiz (boshqa odamning kontaktini emas)
            if contact.get("user_id") != frm.get("id"):
                tg_send(chat_id, T["own"])
                return
            pending = db.nonce_by_chat(chat_id)
            if not pending:
                tg_send(chat_id, T["expired"], reply_markup={"remove_keyboard": True})
                return
            phone = norm_phone(contact.get("phone_number"))
            db.nonce_verify(pending["nonce"], phone)
            if pending["role"] == "master" and not db.master_exists(phone):
                tg_send(chat_id, T["notMaster"], reply_markup={"remove_keyboard": True})
                return
            tg_send(chat_id, T["ok"], reply_markup={"remove_keyboard": True})

    def loop():
        offset = 0
        while not stop.is_set():
            try:
                updates = _call("getUpdates", {"offset": offset, "timeout": 30, "allowed_updates": ["message"]})
                for u in updates:
                    offset = u["update_id"] + 1
                    try:
                        handle(u)
                    except Exception as e:  # noqa: BLE001
                        print("bot:", e)
            except Exception as e:  # noqa: BLE001
                print("Telegram polling:", e)
                stop.wait(5)

    threading.Thread(target=loop, daemon=True, name="telegram-bot").start()
    print(f"🤖 Telegram bot ishga tushdi: @{bot_username()}")
    return stop.set
