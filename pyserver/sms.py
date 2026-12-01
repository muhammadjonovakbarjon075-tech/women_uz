"""SMS yuborish — Eskiz.uz. Sozlash: ESKIZ_EMAIL, ESKIZ_PASSWORD, ESKIZ_FROM (standart "4546").
Eskiz SMS matnini oldindan moderatsiyadan o'tkazadi — kabinetda
"MIRRA: tasdiqlash kodingiz {code}" shablonini tasdiqlating.
Kalitlar bo'lmasa (dev rejimi) kod server konsoliga chiqariladi."""
import os
import re
import threading

import requests

API = "https://notify.eskiz.uz/api"
_state = {"token": None}
_lock = threading.Lock()


def sms_configured():
    return bool(os.environ.get("ESKIZ_EMAIL") and os.environ.get("ESKIZ_PASSWORD"))


def _login():
    r = requests.post(f"{API}/auth/login", data={"email": os.environ["ESKIZ_EMAIL"], "password": os.environ["ESKIZ_PASSWORD"]}, timeout=15)
    try:
        token = r.json()["data"]["token"]
    except (ValueError, KeyError, TypeError):
        raise RuntimeError(f"Eskiz login: {r.status_code}") from None
    _state["token"] = token


def send_sms(phone, text):
    if not sms_configured():
        print(f"📱 [DEV SMS] {phone}: {text}")
        return {"dev": True}
    with _lock:
        if not _state["token"]:
            _login()

    def send():
        return requests.post(f"{API}/message/sms/send", timeout=15,
                             headers={"authorization": f"Bearer {_state['token']}"},
                             data={"mobile_phone": re.sub(r"\D", "", phone), "message": text,
                                   "from": os.environ.get("ESKIZ_FROM") or "4546"})

    r = send()
    if r.status_code == 401:  # token muddati tugagan
        with _lock:
            _login()
        r = send()
    if not r.ok:
        raise RuntimeError(f"Eskiz send: {r.status_code} {r.text[:200]}")
    return {"dev": False}
