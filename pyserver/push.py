"""Web Push: ilova yopiq bo'lsa ham usta/mijoz yangi xabar haqida bildirishnoma oladi.

VAPID kalitlari: VAPID_PUBLIC_KEY + VAPID_PRIVATE_KEY muhit o'zgaruvchilari,
bo'lmasa birinchi ishga tushishda yaratilib vapid.json ga saqlanadi.
"""
import base64
import json
import os

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

_keys = {}


def _b64url(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _generate():
    pk = ec.generate_private_key(ec.SECP256R1())
    priv = pk.private_numbers().private_value.to_bytes(32, "big")
    pub = pk.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    return {"publicKey": _b64url(pub), "privateKey": _b64url(priv)}


def init_push(path):
    if os.environ.get("VAPID_PUBLIC_KEY") and os.environ.get("VAPID_PRIVATE_KEY"):
        keys = {"publicKey": os.environ["VAPID_PUBLIC_KEY"], "privateKey": os.environ["VAPID_PRIVATE_KEY"]}
    elif os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            keys = json.load(f)
    else:
        keys = _generate()
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(keys, f)
    _keys.update(keys)
    return keys["publicKey"]


def send_push(sub, payload):
    """'ok' | 'gone' (obuna bekor qilingan — bazadan o'chirish kerak) | 'error'"""
    try:
        from pywebpush import WebPushException, webpush
    except ImportError:
        return "error"
    try:
        webpush(
            subscription_info=sub,
            data=json.dumps(payload, ensure_ascii=False),
            vapid_private_key=_keys["privateKey"],
            vapid_claims={"sub": os.environ.get("VAPID_CONTACT") or "mailto:admin@example.com"},
            ttl=86400,
            headers={"Urgency": "high"},
            timeout=10,
        )
        return "ok"
    except WebPushException as e:
        code = getattr(e.response, "status_code", None)
        if code in (404, 410):
            return "gone"
        print("push xatosi:", code or e)
        return "error"
    except Exception as e:  # noqa: BLE001
        print("push xatosi:", e)
        return "error"
