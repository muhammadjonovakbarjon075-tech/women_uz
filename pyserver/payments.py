"""Oldindan to'lov (zaklad): Payme Merchant API va Click SHOP API.

Mijoz band qilishni tasdiqlagach, xizmat narxining DEPOSIT_PERCENT foizini (standart 30%) oldindan to'laydi.
Payme: PAYME_MERCHANT_ID, PAYME_KEY, PAYME_TEST=1 — test muhit. Endpoint: https://DOMEN/api/payments/payme
Click: CLICK_SERVICE_ID, CLICK_MERCHANT_ID, CLICK_SECRET_KEY.
  Prepare URL: https://DOMEN/api/payments/click/prepare, Complete URL: https://DOMEN/api/payments/click/complete
"""
import base64
import hashlib
import hmac
import os
from urllib.parse import urlencode

from .db import now_ms

PAYME_TIMEOUT = 12 * 60 * 60 * 1000  # Payme talabi: 12 soatda bajarilmagan tranzaksiya bekor qilinadi


def _env(k):
    return os.environ.get(k, "")


def payment_config():
    try:
        pct = int(float(_env("DEPOSIT_PERCENT") or 30)) or 30
    except ValueError:
        pct = 30
    return {
        "payme": bool(_env("PAYME_MERCHANT_ID") and _env("PAYME_KEY")),
        "click": bool(_env("CLICK_SERVICE_ID") and _env("CLICK_MERCHANT_ID") and _env("CLICK_SECRET_KEY")),
        "depositPercent": max(1, min(100, pct)),
    }


def deposit_amount(price):
    # 100 so'mgacha yaxlitlash (JS Math.round bilan bir xil: .5 yuqoriga)
    import math
    return int(math.floor(price * payment_config()["depositPercent"] / 100 / 100 + 0.5) * 100)


def payment_url(provider, order, return_url):
    if provider == "payme":
        host = "https://test.paycom.uz" if _env("PAYME_TEST") == "1" else "https://checkout.paycom.uz"
        params = f"m={_env('PAYME_MERCHANT_ID')};ac.order_id={order['id']};a={order['amount'] * 100};c={return_url}"
        return f"{host}/{base64.b64encode(params.encode()).decode()}"
    q = urlencode({
        "service_id": _env("CLICK_SERVICE_ID"), "merchant_id": _env("CLICK_MERCHANT_ID"),
        "amount": str(order["amount"]), "transaction_param": order["id"], "return_url": return_url,
    })
    return f"https://my.click.uz/services/pay?{q}"


def _msg(uz, ru=None, en=None):
    return {"uz": uz, "ru": ru or uz, "en": en or uz}


def safe_eq(a, b):
    h = lambda x: hashlib.sha256(str(x).encode()).digest()  # noqa: E731
    return hmac.compare_digest(h(a), h(b))


def _num(v, default=0):
    try:
        n = float(v)
        return n if n == n else default
    except (TypeError, ValueError):
        return default


# ===================================================================== PAYME
def make_payme(db, on_paid):
    def handle(auth_header, body):
        body = body if isinstance(body, dict) else {}
        id_ = body.get("id")
        err = lambda code, message, data=None: {"error": {"code": code, "message": message, **({"data": data} if data else {})}, "id": id_}  # noqa: E731
        ok = lambda result: {"result": result, "id": id_}  # noqa: E731

        # Avtorizatsiya: "Basic base64(Paycom:KEY)"
        key = _env("PAYME_KEY")
        expected = "Basic " + base64.b64encode(f"Paycom:{key}".encode()).decode()
        if not key or not auth_header or not safe_eq(auth_header, expected):
            return err(-32504, _msg("Ruxsat yo'q", "Недостаточно привилегий", "Insufficient privileges"))
        p = body.get("params") if isinstance(body.get("params"), dict) else {}

        def check_order(account, amount):
            oid = account.get("order_id") if isinstance(account, dict) else ""
            order = db.order(str(oid if oid is not None else ""))
            if not order:
                return err(-31050, _msg("Buyurtma topilmadi", "Заказ не найден", "Order not found"), "order_id"), None
            if order["status"] != "created":
                return err(-31051, _msg("Buyurtma to'lab bo'lingan yoki bekor qilingan", "Заказ уже оплачен или отменён", "Order is not payable"), "order_id"), None
            if _num(amount, -1) != order["amount"] * 100:
                return err(-31001, _msg("Noto'g'ri summa", "Неверная сумма", "Incorrect amount")), None
            return None, order

        def view(t):
            return {
                "create_time": t["create_time"], "perform_time": t["perform_time"] or 0, "cancel_time": t["cancel_time"] or 0,
                "transaction": f"{t['order_id']}:{t['id'][-6:]}", "state": t["state"], "reason": t["reason"],
            }

        cannot = lambda: err(-31008, _msg("Amalni bajarib bo'lmaydi", "Невозможно выполнить операцию", "Cannot perform"))  # noqa: E731
        timed_out = lambda: err(-31008, _msg("Tranzaksiya muddati o'tgan", "Истекло время транзакции", "Transaction timed out"))  # noqa: E731
        not_found = lambda: err(-31003, _msg("Tranzaksiya topilmadi", "Транзакция не найдена", "Transaction not found"))  # noqa: E731
        method = body.get("method")
        tid = str(p.get("id"))

        if method == "CheckPerformTransaction":
            e, _ = check_order(p.get("account"), p.get("amount"))
            return e or ok({"allow": True})

        if method == "CreateTransaction":
            existing = db.payme_txn(tid)
            if existing:
                if existing["state"] != 1:
                    return cannot()
                if now_ms() - existing["create_time"] > PAYME_TIMEOUT:
                    db.payme_update(existing["id"], {"state": -1, "cancel_time": now_ms(), "reason": 4})
                    return timed_out()
                return ok({"create_time": existing["create_time"], "transaction": view(existing)["transaction"], "state": existing["state"]})
            e, order = check_order(p.get("account"), p.get("amount"))
            if e:
                return e
            if db.payme_active_for_order(order["id"]):
                return err(-31050, _msg("Buyurtma uchun boshqa to'lov jarayonda", "Заказ ожидает другой оплаты", "Order is busy"), "order_id")
            t = db.payme_create(tid, order["id"], int(_num(p.get("amount"))), int(_num(p.get("time"))) or now_ms())
            return ok({"create_time": t["create_time"], "transaction": view(t)["transaction"], "state": t["state"]})

        if method == "PerformTransaction":
            t = db.payme_txn(tid)
            if not t:
                return not_found()
            if t["state"] == 2:
                return ok({"transaction": view(t)["transaction"], "perform_time": t["perform_time"], "state": 2})
            if t["state"] != 1:
                return cannot()
            if now_ms() - t["create_time"] > PAYME_TIMEOUT:
                db.payme_update(t["id"], {"state": -1, "cancel_time": now_ms(), "reason": 4})
                return timed_out()
            now = now_ms()
            u = db.payme_update(t["id"], {"state": 2, "perform_time": now})
            order = db.mark_order_paid(t["order_id"], "payme")
            if order:
                on_paid(order)
            return ok({"transaction": view(u)["transaction"], "perform_time": now, "state": 2})

        if method == "CancelTransaction":
            t = db.payme_txn(tid)
            if not t:
                return not_found()
            if t["state"] in (1, 2):
                state = -1 if t["state"] == 1 else -2
                u = db.payme_update(t["id"], {"state": state, "cancel_time": now_ms(), "reason": int(_num(p.get("reason"))) or None})
                db.cancel_order(t["order_id"], state == -2)
                return ok({"transaction": view(u)["transaction"], "cancel_time": u["cancel_time"], "state": state})
            return ok({"transaction": view(t)["transaction"], "cancel_time": t["cancel_time"], "state": t["state"]})

        if method == "CheckTransaction":
            t = db.payme_txn(tid)
            return ok(view(t)) if t else not_found()

        if method == "GetStatement":
            rows = db.payme_statement(int(_num(p.get("from"))), int(_num(p.get("to"))) or now_ms())
            return ok({"transactions": [
                {"id": t["id"], "time": t["payme_time"], "amount": t["amount"], "account": {"order_id": t["order_id"]}, **view(t)}
                for t in rows]})

        return err(-32601, _msg("Metod topilmadi", "Метод не найден", "Method not found"))

    return handle


# ===================================================================== CLICK
def _md5(s):
    return hashlib.md5(s.encode()).hexdigest()


def make_click(db, on_paid):
    def handle(stage, f):
        g = lambda k: "" if f.get(k) is None else str(f.get(k))  # noqa: E731
        base = {"click_trans_id": f.get("click_trans_id"), "merchant_trans_id": f.get("merchant_trans_id")}
        fail = lambda error, note: {**base, "error": error, "error_note": note}  # noqa: E731
        action = _num(f.get("action"), -1)
        secret = _env("CLICK_SECRET_KEY")
        if stage == "prepare":
            src = f"{g('click_trans_id')}{g('service_id')}{secret}{g('merchant_trans_id')}{g('amount')}{g('action')}{g('sign_time')}"
        else:
            src = f"{g('click_trans_id')}{g('service_id')}{secret}{g('merchant_trans_id')}{g('merchant_prepare_id')}{g('amount')}{g('action')}{g('sign_time')}"
        if not secret or not f.get("sign_string") or not safe_eq(_md5(src), g("sign_string")):
            return fail(-1, "SIGN CHECK FAILED!")
        if g("service_id") != _env("CLICK_SERVICE_ID"):
            return fail(-8, "Error in request from click")
        if (stage == "prepare" and action != 0) or (stage == "complete" and action != 1):
            return fail(-3, "Action not found")

        order = db.order(g("merchant_trans_id"))
        if not order:
            return fail(-5, "Order does not exist")
        if order["status"] == "paid":
            return fail(-4, "Already paid")
        if order["status"] == "cancelled":
            return fail(-9, "Transaction cancelled")
        if abs(_num(f.get("amount"), -1e18) - order["amount"]) > 0.01:
            return fail(-2, "Incorrect parameter amount")

        if stage == "prepare":
            t = db.click_prepare(g("click_trans_id"), order["id"], order["amount"])
            return {**base, "merchant_prepare_id": t["prepare_id"], "error": 0, "error_note": "Success"}
        t = db.click_txn(g("click_trans_id"))
        if not t or str(t["prepare_id"]) != g("merchant_prepare_id"):
            return fail(-6, "Transaction does not exist")
        if _num(f.get("error")) < 0:
            db.click_update(t["click_trans_id"], "cancelled")
            return fail(-9, "Transaction cancelled")
        db.click_update(t["click_trans_id"], "paid")
        paid = db.mark_order_paid(order["id"], "click")
        if paid:
            on_paid(paid)
        return {**base, "merchant_confirm_id": t["prepare_id"], "error": 0, "error_note": "Success"}

    return handle
