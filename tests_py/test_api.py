"""Server API testlari: kirish (OTP), chat (WebSocket), band qilish, Payme/Click, admin, xavfsizlik.
Ishga tushirish: python -m pytest"""
import base64
import hashlib
import sqlite3
import time
from urllib.parse import urlencode

import pytest

from conftest import Api, drain, send, start_server, wait_for

S = {}


@pytest.fixture(scope="module", autouse=True)
def server(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("mirra")
    proc, port = start_server(tmp, {
        "ADMIN_CODE": "test-admin", "PAYME_MERCHANT_ID": "m123", "PAYME_KEY": "payme-secret", "CLICK_SERVICE_ID": "111",
        "CLICK_MERCHANT_ID": "222", "CLICK_SECRET_KEY": "click-secret", "DEPOSIT_PERCENT": "30",
    })
    S["api"] = Api(port)
    S["db"] = str(tmp / "test.db")
    yield
    for k in ("ws1", "ws2"):
        if k in S:
            S[k].close()
    proc.kill()


def api(*a, **kw):
    return S["api"](*a, **kw)


def login(role, phone, name):
    st, d = api("/api/auth/request", "POST", {"role": role, "phone": phone, "consent": True})
    assert st == 200, d
    assert len(d["devCode"]) == 6 and d["devCode"].isdigit()
    st, d2 = api("/api/auth/verify", "POST", {"role": role, "phone": phone, "name": name, "code": d["devCode"]})
    assert st == 200, d2
    return d2


def test_consent_required():
    st, d = api("/api/auth/request", "POST", {"role": "client", "phone": "+998935559999"})
    assert st == 400 and "rozilik" in d["error"]


def test_russian_errors():
    st, d = api("/api/auth/request", "POST", {"role": "client", "phone": "1", "consent": True}, headers={"x-lang": "ru"})
    assert st == 400 and d["error"] == "Введите номер в формате +998 XX XXX XX XX"


def test_bad_phone():
    assert api("/api/auth/request", "POST", {"role": "client", "phone": "12345", "consent": True})[0] == 400


def test_wrong_code_counts_attempts():
    phone = "+998935550000"
    api("/api/auth/request", "POST", {"role": "client", "phone": phone, "consent": True})
    st, d = api("/api/auth/verify", "POST", {"role": "client", "phone": phone, "code": "000000"})
    assert st == 400 and "noto'g'ri" in d["error"]


def test_code_resend_cooldown():
    assert api("/api/auth/request", "POST", {"role": "client", "phone": "+998935550000", "consent": True})[0] == 429


def test_unknown_master_rejected():
    assert api("/api/auth/request", "POST", {"role": "master", "phone": "+998911111111", "consent": True})[0] == 403


def test_login_client_and_demo_master():
    S["client"] = login("client", "90 111 22 33", "Aziza")
    S["master"] = login("master", "+998900000001", "")
    assert S["client"]["user"]["role"] == "client"
    assert S["master"]["user"]["name"] == "Dilnoza Karimova", "usta nomi bo'sh ism bilan o'chib ketmasligi kerak"


def test_auth_required():
    assert api("/api/conversations")[0] == 401
    assert api("/api/conversations", token="x" * 48)[0] == 401


def test_bad_json():
    assert api("/api/auth/request", "POST", "{not json", headers={"content-type": "application/json"})[0] == 400


def test_chat_message_and_read():
    st, d = api("/api/conversations", "POST", {"masterId": S["master"]["user"]["id"]}, token=S["client"]["token"])
    S["conv"] = d["conversation"]
    S["ws1"] = S["api"].ws(S["client"]["token"])
    S["ws2"] = S["api"].ws(S["master"]["token"])
    send(S["ws1"], {"type": "send", "convId": S["conv"]["id"], "kind": "text", "body": "Salom! <script>x</script>", "clientId": "c1"})
    got = wait_for(S["ws2"], lambda e: e["type"] == "message")
    assert got["message"]["body"] == "Salom! <script>x</script>"
    send(S["ws2"], {"type": "read", "convId": S["conv"]["id"]})
    read = wait_for(S["ws1"], lambda e: e["type"] == "read")
    assert read["at"] > 0


def test_cannot_write_to_foreign_conversation():
    other = login("client", "+998935551111", "Begona")
    ws3 = S["api"].ws(other["token"])
    send(ws3, {"type": "send", "convId": S["conv"]["id"], "kind": "text", "body": "hack"})
    time.sleep(0.3)
    _, d = api(f"/api/conversations/{S['conv']['id']}/messages", token=S["client"]["token"])
    assert not any(m["body"] == "hack" for m in d["messages"])
    assert api(f"/api/conversations/{S['conv']['id']}/messages", token=other["token"])[0] == 404
    ws3.close()


def test_booking_master_offers_client_accepts():
    ws1, ws2, cid = S["ws1"], S["ws2"], S["conv"]["id"]
    send(ws1, {"type": "send", "convId": cid, "kind": "booking", "meta": {"service": "X", "date": "2030-01-01", "time": "10:00", "price": 100000}})
    drain(ws2, 0.3)
    assert not any((e.get("message") or {}).get("kind") == "booking" for e in ws2.queue), "mijoz booking yubora olmaydi"
    for tm, price in (("11:00", 650000), ("14:00", 500000)):
        send(ws2, {"type": "send", "convId": cid, "kind": "booking", "meta": {"service": "Balayage", "date": "2030-01-01", "time": tm, "duration": 120, "price": price}})
    S["b1"] = wait_for(ws1, lambda e: e["type"] == "message" and e["message"]["kind"] == "booking")["message"]
    S["b2"] = wait_for(ws1, lambda e: e["type"] == "message" and e["message"]["kind"] == "booking")["message"]
    assert S["b1"]["meta"]["price"] == 650000 and isinstance(S["b1"]["meta"]["price"], int)
    for b in (S["b1"], S["b2"]):
        send(ws1, {"type": "booking_reply", "messageId": b["id"], "accept": True})
        upd = wait_for(ws2, lambda e, b=b: e["type"] == "message_update" and e["message"]["id"] == b["id"])
        assert upd["message"]["meta"]["status"] == "accepted"


def test_upcoming_bookings_both_sides():
    _, c = api("/api/bookings", token=S["client"]["token"])
    _, m = api("/api/bookings", token=S["master"]["token"])
    assert len(c["bookings"]) == 2 and len(m["bookings"]) == 2
    assert c["bookings"][0]["other_name"] == "Dilnoza Karimova"
    assert m["bookings"][0]["other_name"] == "Aziza"


def test_booking_past_and_conflict():
    ws1, ws2, cid = S["ws1"], S["ws2"], S["conv"]["id"]
    send(ws2, {"type": "send", "convId": cid, "kind": "booking", "meta": {"service": "X", "date": "2020-01-01", "time": "10:00", "duration": 60}})
    assert "O'tib ketgan" in wait_for(ws2, lambda e: e["type"] == "error")["error"]
    send(ws2, {"type": "send", "convId": cid, "kind": "booking", "meta": {"service": "X", "date": "2030-01-01", "time": "12:00", "duration": 60}})
    assert "boshqa tasdiqlangan" in wait_for(ws2, lambda e: e["type"] == "error")["error"]
    send(ws2, {"type": "send", "convId": cid, "kind": "booking", "meta": {"service": "Y", "date": "2030-01-01", "time": "13:00", "duration": 30}})
    ok = wait_for(ws1, lambda e: e["type"] == "message" and e["message"]["kind"] == "booking")
    assert ok["message"]["meta"]["time"] == "13:00"


def test_malformed_ws_messages_do_not_crash():
    ws1, ws2, cid = S["ws1"], S["ws2"], S["conv"]["id"]
    for raw in ("null", "123", "[1,2]", "{bad"):
        send(ws1, raw)
    send(ws1, {"type": "send", "convId": cid, "kind": "look", "meta": {"items": "not-an-array", "image": 5}})
    send(ws1, {"type": "send", "convId": {"x": 1}, "kind": "text", "body": "x"})
    send(ws1, {"type": "booking_reply", "messageId": {"x": 1}, "accept": True})
    time.sleep(0.2)
    send(ws1, {"type": "send", "convId": cid, "kind": "text", "body": "hali tirikman", "clientId": "alive"})
    assert wait_for(ws2, lambda e: e["type"] == "message" and e["message"]["body"] == "hali tirikman")


def test_message_right_after_connect_is_not_lost():
    """Ulangan zahoti yuborilgan xabar ham yetib boradi (handshake va ro'yxatga olish orasidagi poyga yo'q)."""
    cid = S["conv"]["id"]
    for i in range(15):
        fresh = S["api"].ws(S["master"]["token"])
        send(S["ws1"], {"type": "send", "convId": cid, "kind": "text", "body": f"tez-{i}"})
        assert wait_for(fresh, lambda e, i=i: e["type"] == "message" and e["message"]["body"] == f"tez-{i}")
        fresh.close()


def test_session_tokens_hashed():
    con = sqlite3.connect(S["db"])
    rows = [r[0] for r in con.execute("SELECT token FROM sessions")]
    con.close()
    assert rows and S["client"]["token"] not in rows
    assert all(len(t) == 64 and all(ch in "0123456789abcdef" for ch in t) for t in rows)


def payme(method, params, key="payme-secret"):
    auth = "Basic " + base64.b64encode(f"Paycom:{key}".encode()).decode()
    return api("/api/payments/payme", "POST", {"method": method, "params": params, "id": 1}, headers={"authorization": auth})[1]


def test_payme_full_flow():
    st, o = api("/api/orders", "POST", {"bookingId": S["b1"]["id"], "provider": "payme"}, token=S["client"]["token"])
    assert st == 200, o
    assert o["order"]["amount"] == 195000
    assert o["url"].startswith("https://checkout.paycom.uz/")
    oid, amount = o["order"]["id"], 195000 * 100
    acc = {"order_id": oid}
    assert payme("CheckPerformTransaction", {"amount": amount, "account": acc}, "wrong")["error"]["code"] == -32504
    assert payme("CheckPerformTransaction", {"amount": 1, "account": acc})["error"]["code"] == -31001
    assert payme("CheckPerformTransaction", {"amount": amount, "account": {"order_id": "nope"}})["error"]["code"] == -31050
    assert payme("CheckPerformTransaction", {"amount": amount, "account": acc})["result"]["allow"] is True
    now = int(time.time() * 1000)
    c = payme("CreateTransaction", {"id": "pm-1", "time": now, "amount": amount, "account": acc})
    assert c["result"]["state"] == 1
    c2 = payme("CreateTransaction", {"id": "pm-1", "time": now, "amount": amount, "account": acc})
    assert c2["result"]["create_time"] == c["result"]["create_time"]
    assert payme("CreateTransaction", {"id": "pm-2", "time": now, "amount": amount, "account": acc})["error"]["code"] == -31050
    assert payme("PerformTransaction", {"id": "pm-1"})["result"]["state"] == 2
    upd = wait_for(S["ws2"], lambda e: e["type"] == "message_update" and e["message"]["id"] == S["b1"]["id"] and e["message"]["meta"].get("payment"))
    assert upd["message"]["meta"]["payment"]["amount"] == 195000
    assert payme("CheckTransaction", {"id": "pm-1"})["result"]["state"] == 2
    assert payme("PerformTransaction", {"id": "pm-1"})["result"]["state"] == 2
    assert payme("CheckPerformTransaction", {"amount": amount, "account": acc})["error"]["code"] == -31051
    assert api("/api/orders", "POST", {"bookingId": S["b1"]["id"], "provider": "payme"}, token=S["client"]["token"])[0] == 409
    st = payme("GetStatement", {"from": 0, "to": int(time.time() * 1000) + 1000})
    assert len(st["result"]["transactions"]) == 1
    assert payme("Foo", {})["error"]["code"] == -32601


def md5(s):
    return hashlib.md5(s.encode()).hexdigest()


def test_click_prepare_complete():
    st, o = api("/api/orders", "POST", {"bookingId": S["b2"]["id"], "provider": "click"}, token=S["client"]["token"])
    assert st == 200 and "my.click.uz" in o["url"]
    oid, amount = o["order"]["id"], o["order"]["amount"]
    t = {"click_trans_id": 777, "service_id": 111, "click_paydoc_id": 1, "merchant_trans_id": oid, "amount": amount,
         "action": 0, "error": 0, "error_note": "", "sign_time": "2030-01-01 10:00:00"}
    sign = md5(f"{t['click_trans_id']}{t['service_id']}click-secret{oid}{amount}{t['action']}{t['sign_time']}")
    H = {"content-type": "application/x-www-form-urlencoded"}
    post = lambda stage, f: api(f"/api/payments/click/{stage}", "POST", urlencode(f), headers=H)[1]  # noqa: E731
    assert post("prepare", {**t, "sign_string": "bad"})["error"] == -1
    bad_sign = md5(f"{t['click_trans_id']}{t['service_id']}click-secret{oid}1{t['action']}{t['sign_time']}")
    assert post("prepare", {**t, "amount": 1, "sign_string": bad_sign})["error"] == -2
    pr = post("prepare", {**t, "sign_string": sign})
    assert pr["error"] == 0
    prep = pr["merchant_prepare_id"]
    c = {**t, "action": 1, "merchant_prepare_id": prep}
    csign = md5(f"{c['click_trans_id']}{c['service_id']}click-secret{oid}{prep}{amount}{c['action']}{c['sign_time']}")
    assert post("complete", {**c, "sign_string": csign})["error"] == 0
    assert post("complete", {**c, "sign_string": csign})["error"] == -4, "ikki marta to'lanmaydi"


def test_upload_only_images():
    st, _ = api("/api/upload", "POST", b"<svg onload=alert(1)>", token=S["client"]["token"], headers={"content-type": "image/png"})
    assert st == 415


def test_upload_too_large():
    st, d = api("/api/upload", "POST", b"\x89PNG" + b"0" * (6 * 1024 * 1024 + 10), token=S["client"]["token"])
    assert st == 413


def test_push_subscription():
    assert api("/api/push/subscribe", "POST", {"endpoint": "http://evil"}, token=S["client"]["token"])[0] == 400
    key = api("/api/push/key", token=S["client"]["token"])[1]["key"]
    assert len(key) > 60
    ok = api("/api/push/subscribe", "POST", {"endpoint": "https://fcm.googleapis.com/fcm/send/abc", "keys": {"p256dh": "x", "auth": "y"}},
             token=S["client"]["token"])
    assert ok[0] == 200


def test_security_headers_and_static():
    r = S["api"].raw("/api/care")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    html = S["api"].raw("/")
    assert html.status_code == 200 and "content-security-policy" in html.headers
    assert S["api"].raw("/admin").status_code == 200
    assert S["api"].raw("/../../etc/passwd").status_code in (200, 404)
    assert "root:" not in S["api"].raw("/..%2f..%2fetc/passwd").text


def test_delete_account():
    u = login("client", "+998935552222", "Vaqtinchalik")
    conv2 = api("/api/conversations", "POST", {"masterId": S["master"]["user"]["id"]}, token=u["token"])[1]["conversation"]
    png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
    st, up = api("/api/upload", "POST", png, token=u["token"], headers={"content-type": "image/png"})
    assert st == 200
    wsu = S["api"].ws(u["token"])
    send(wsu, {"type": "send", "convId": conv2["id"], "kind": "image", "meta": {"url": up["url"]}})
    wait_for(wsu, lambda e: e["type"] == "message")
    wsu.close()
    assert S["api"].raw(up["url"]).status_code == 200
    assert api("/api/me", "DELETE", token=u["token"])[0] == 200
    assert api("/api/conversations", token=u["token"])[0] == 401
    lst = api("/api/conversations", token=S["master"]["token"])[1]["conversations"]
    assert not any(c["id"] == conv2["id"] for c in lst)
    assert S["api"].raw(up["url"]).status_code == 404


def test_admin():
    assert api("/api/admin/stats", token=S["client"]["token"])[0] == 403
    assert api("/api/admin/login", "POST", {"code": "wrong"})[0] == 401
    st, a = api("/api/admin/login", "POST", {"code": "test-admin"})
    assert st == 200
    tok = a["token"]
    s = api("/api/admin/stats", token=tok)[1]
    assert s["bookings"]["accepted"]["count"] == 2
    b = api("/api/admin/bookings", token=tok)[1]
    assert len([x for x in b["bookings"] if (x["meta"].get("payment") or {}).get("status") == "paid"]) == 2
    st, nm = api("/api/admin/masters", "POST", {"name": "Yangi Usta", "phone": "+998901234500", "specialty": "Stilist"}, token=tok)
    assert st == 200
    assert api("/api/admin/masters", "POST", {"name": "Yangi Usta", "phone": "+998901234500"}, token=tok)[0] == 409
    st, pu = api(f"/api/admin/users/{nm['user']['id']}", "PATCH", {"rating": 9}, token=tok)
    assert pu["user"]["rating"] == 5
    assert len(api("/api/admin/users?role=master", token=tok)[1]["users"]) == 4
    assert api("/api/admin/care", "POST", {"url": "https://youtu.be/dQw4w9WgXcQ", "topic": "masks"}, token=tok)[0] == 200
    assert api("/api/admin/care", "POST", {"url": "nope", "topic": "masks"}, token=tok)[0] == 400
    care = api("/api/care")[1]
    assert care["videos"]["masks"][0]["youtube_id"] == "dQw4w9WgXcQ"
    vid = care["videos"]["masks"][0]["id"]
    assert api(f"/api/admin/care/{vid}", "PATCH", {"pinned": True}, token=tok)[0] == 200
    assert api(f"/api/admin/care/{vid}", "DELETE", token=tok)[0] == 200
    assert api("/api/admin/care/sync", "POST", token=tok)[0] == 400
    assert api(f"/api/admin/users/{nm['user']['id']}", "DELETE", token=tok)[0] == 200



# ---------------------------------------------------------------- ONLAYN NAVBAT, JADVAL, PORTFOLIO
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")


def tomorrow():
    return time.strftime("%Y-%m-%d", time.gmtime(time.time() + 5 * 3600 + 86400))


def test_appointment_free_busy_and_schedule():
    day = tomorrow()
    mid = S["master"]["user"]["id"]
    st, svc = api("/api/services")
    assert st == 200 and any(s["id"] == "nails" for s in svc["services"]) and svc["hours"]["start"] == "09:00"
    c1 = login("client", "+998935553001", "Nigora")
    c2 = login("client", "+998935553002", "Kamola")
    st, sl = api(f"/api/slots?masterId={mid}&date={day}&service=nails")
    assert st == 200 and next(s for s in sl["slots"] if s["time"] == "10:00")["free"]

    wsm = S["api"].ws(S["master"]["token"])
    st, ok = api("/api/appointments", "POST", {"masterId": mid, "service": "nails", "date": day, "time": "10:00"}, token=c1["token"])
    assert st == 200, ok
    assert ok["booking"]["meta"]["status"] == "accepted" and ok["booking"]["meta"]["duration"] == 90
    ev = wait_for(wsm, lambda e: e["type"] == "message" and e["message"]["kind"] == "booking")
    assert ev["message"]["meta"]["time"] == "10:00"
    wsm.close()

    st, busy = api("/api/appointments", "POST", {"masterId": mid, "service": "henna", "date": day, "time": "10:30"},
                   token=c2["token"], headers={"x-lang": "ru"})
    assert st == 409 and busy["error"] == "Это время занято"
    assert "10:30" not in busy["free"] and "09:00" in busy["free"] and "11:30" in busy["free"] and "09:30" not in busy["free"]

    sm = api(f"/api/schedule?from={day}&days=1", token=S["master"]["token"])[1]
    item = next(i for i in sm["items"] if i["time"] == "10:00" and i["masterId"] == mid)
    assert item["client"] == "Nigora"
    hidden = next(i for i in api(f"/api/schedule?from={day}&days=1", token=c2["token"])[1]["items"] if i["id"] == item["id"])
    assert hidden["client"] is None and hidden["service"] is None and hidden["mine"] is False
    own = next(i for i in api(f"/api/schedule?from={day}&days=1", token=c1["token"])[1]["items"] if i["id"] == item["id"])
    assert own["mine"] is True
    anon = next(i for i in api(f"/api/schedule?from={day}&days=1")[1]["items"] if i["id"] == item["id"])
    assert anon["client"] is None

    assert api(f"/api/appointments/{item['id']}/cancel", "POST", token=c2["token"])[0] == 404
    st, cn = api(f"/api/appointments/{item['id']}/cancel", "POST", token=c1["token"])
    assert cn["booking"]["meta"]["status"] == "cancelled"
    assert api("/api/appointments", "POST", {"masterId": mid, "service": "henna", "date": day, "time": "10:30"}, token=c2["token"])[0] == 200


def test_appointment_validation():
    day = tomorrow()
    mid = S["master"]["user"]["id"]
    c = login("client", "+998935553003", "Dilfuza")

    def post(**kw):
        return api("/api/appointments", "POST", {"masterId": mid, "service": "nails", "date": day, "time": "12:00", **kw}, token=c["token"])[0]
    assert post(time="25:00") == 400
    assert post(date="2020-01-01") == 400
    assert post(date="2099-01-01") == 400
    assert post(date="2030-02-30") == 400
    assert post(time="19:00") == 400
    assert post(time="12:10") == 400
    assert post(service="nope") == 400
    assert post(masterId=c["user"]["id"]) == 404
    assert api("/api/appointments", "POST", {}, token=S["master"]["token"])[0] == 403
    assert api("/api/appointments", "POST", {})[0] == 401


def test_portfolio():
    mt = S["master"]["token"]
    st, up = api("/api/upload", "POST", PNG, token=mt, headers={"content-type": "image/png"})
    st, add = api("/api/portfolio", "POST", {"category": "brow", "style": "fox", "image": up["url"], "caption": "Lisa qosh"}, token=mt)
    assert st == 200, add
    assert add["item"]["master_name"] == S["master"]["user"]["name"]
    assert api("/api/portfolio", "POST", {"category": "brow", "style": "xxx", "image": up["url"]}, token=mt)[0] == 400
    assert api("/api/portfolio", "POST", {"category": "brow", "style": "fox", "image": "/uploads/nope.png"}, token=mt)[0] == 400
    c = login("client", "+998935553004", "Zarina")
    assert api("/api/portfolio", "POST", {"category": "brow", "style": "fox", "image": up["url"]}, token=c["token"])[0] == 403
    st, lst = api("/api/portfolio?category=brow&style=fox")
    assert st == 200 and lst["items"][0]["id"] == add["item"]["id"]
    assert api("/api/portfolio?category=brow&style=arch")[1]["items"] == []
    assert api(f"/api/portfolio/{add['item']['id']}", "DELETE", token=c["token"])[0] == 403
    assert api(f"/api/portfolio/{add['item']['id']}", "DELETE", token=mt)[0] == 200
    assert api("/api/portfolio?category=brow&style=fox")[1]["items"] == []
    assert S["api"].raw(up["url"]).status_code == 404
    # Suhbatdagi rasm portfolioga qo'shilsa — nusxa olinadi, o'chirilganda asl rasm qoladi
    st, up2 = api("/api/upload", "POST", PNG, token=mt, headers={"content-type": "image/png"})
    con = sqlite3.connect(S["db"])
    con.execute("UPDATE messages SET meta = ? WHERE id = (SELECT id FROM messages LIMIT 1)", (f'{{"url":"{up2["url"]}"}}',))
    con.commit(); con.close()
    st, add2 = api("/api/portfolio", "POST", {"category": "hair", "style": "ombre", "image": up2["url"]}, token=mt)
    assert st == 200 and add2["item"]["image"] != up2["url"]
    assert api(f"/api/portfolio/{add2['item']['id']}", "DELETE", token=mt)[0] == 200
    assert S["api"].raw(up2["url"]).status_code == 200
