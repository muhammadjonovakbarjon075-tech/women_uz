"""Telegram bot: to'liq kirish oqimi va bildirishnomalar — soxta Telegram serveri bilan (haqiqiy token kerak emas)."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from conftest import Api, free_port, send, start_server

queue, sent = [], []
lock = threading.Lock()
state = {"update_id": 1}
S = {}


class Mock(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("content-length") or 0))
        data = json.loads(body) if body else {}
        method = self.path.split("/")[-1]

        def ok(result):
            out = json.dumps({"ok": True, "result": result}).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        if not self.path.startswith("/bottest-token/"):
            self.send_response(401)
            self.end_headers()
            return
        if method == "getUpdates":
            end = time.time() + 0.3
            while time.time() < end:
                with lock:
                    if queue:
                        break
                time.sleep(0.02)
            with lock:
                items = [u for u in queue if u["update_id"] >= data.get("offset", 0)]
                queue.clear()
            return ok(items)
        if method == "sendMessage":
            with lock:
                sent.append(data)
            return ok({"message_id": len(sent)})
        return ok(True)


def push(message):
    with lock:
        queue.append({"update_id": state["update_id"], "message": message})
        state["update_id"] += 1


def wait_sent(pred, timeout=5):
    end = time.time() + timeout
    while time.time() < end:
        with lock:
            for m in sent:
                if pred(m):
                    return m
        time.sleep(0.03)
    raise AssertionError("bot kutilgan xabarni yubormadi")


@pytest.fixture(scope="module", autouse=True)
def server(tmp_path_factory):
    mport = free_port()
    mock = ThreadingHTTPServer(("127.0.0.1", mport), Mock)
    threading.Thread(target=mock.serve_forever, daemon=True).start()
    tmp = tmp_path_factory.mktemp("tg")
    proc, port = start_server(tmp, {
        "TELEGRAM_BOT_TOKEN": "test-token", "TELEGRAM_BOT_USERNAME": "mirra_test_bot",
        "TELEGRAM_API_BASE": f"http://127.0.0.1:{mport}", "PUBLIC_URL": "https://mirra.example",
        "NODE_ENV": "production", "DEMO_MODE": "",
    })
    S["api"] = Api(port)
    yield
    proc.kill()
    mock.shutdown()


def api(*a, **kw):
    return S["api"](*a, **kw)


def test_production_only_telegram():
    m = api("/api/auth/methods")[1]
    assert m["telegram"] is True and m["bot"] == "mirra_test_bot"
    assert m["sms"] is False
    assert api("/api/auth/request", "POST", {"role": "client", "phone": "+998901112299", "consent": True})[0] == 503


def test_telegram_login_flow():
    st, start = api("/api/auth/telegram/start", "POST", {"role": "client", "name": "Zarina", "consent": True})
    assert st == 200
    assert start["url"].startswith("https://t.me/mirra_test_bot?start=")
    nonce = start["nonce"]
    push({"chat": {"id": 111}, "from": {"id": 111, "language_code": "ru"}, "text": f"/start {nonce}"})
    welcome = wait_sent(lambda m: m["chat_id"] == 111 and (m.get("reply_markup") or {}).get("keyboard"))
    assert "Добро пожаловать" in welcome["text"]
    assert welcome["reply_markup"]["keyboard"][0][0]["request_contact"] is True
    assert api(f"/api/auth/telegram/poll?nonce={nonce}")[0] == 202
    push({"chat": {"id": 111}, "from": {"id": 111}, "contact": {"phone_number": "998907770000", "user_id": 999}})
    wait_sent(lambda m: m["chat_id"] == 111 and ("своим" in m["text"] or "o'z" in m["text"]))
    assert api(f"/api/auth/telegram/poll?nonce={nonce}")[0] == 202
    push({"chat": {"id": 111}, "from": {"id": 111, "language_code": "ru"}, "contact": {"phone_number": "998901112299", "user_id": 111}})
    wait_sent(lambda m: m["chat_id"] == 111 and "подтверждён" in m["text"])
    st, done = api(f"/api/auth/telegram/poll?nonce={nonce}")
    assert st == 200
    assert done["user"]["phone"] == "+998901112299" and done["user"]["name"] == "Zarina"
    S["client"] = done
    assert api(f"/api/auth/telegram/poll?nonce={nonce}")[0] == 410


def test_unknown_master_via_telegram():
    start = api("/api/auth/telegram/start", "POST", {"role": "master", "name": "X", "consent": True})[1]
    push({"chat": {"id": 222}, "from": {"id": 222}, "text": f"/start {start['nonce']}"})
    wait_sent(lambda m: m["chat_id"] == 222 and (m.get("reply_markup") or {}).get("keyboard"))
    push({"chat": {"id": 222}, "from": {"id": 222}, "contact": {"phone_number": "998935554433", "user_id": 222}})
    msg = wait_sent(lambda m: m["chat_id"] == 222 and not (m.get("reply_markup") or {}).get("keyboard"))
    assert "ustalar ro'yxatida yo'q" in msg["text"]
    assert api(f"/api/auth/telegram/poll?nonce={start['nonce']}")[0] == 403


def test_offline_notification_via_telegram():
    st = api("/api/auth/telegram/start", "POST", {"role": "master", "name": "", "consent": True})[1]
    push({"chat": {"id": 333}, "from": {"id": 333}, "text": f"/start {st['nonce']}"})
    wait_sent(lambda m: m["chat_id"] == 333 and (m.get("reply_markup") or {}).get("keyboard"))
    push({"chat": {"id": 333}, "from": {"id": 333}, "contact": {"phone_number": "998900000001", "user_id": 333}})
    wait_sent(lambda m: m["chat_id"] == 333 and "tasdiqlandi" in m["text"])
    master = api(f"/api/auth/telegram/poll?nonce={st['nonce']}")[1]
    assert master["user"]["name"] == "Dilnoza Karimova"
    conv = api("/api/conversations", "POST", {"masterId": master["user"]["id"]}, token=S["client"]["token"])[1]["conversation"]
    ws = S["api"].ws(S["client"]["token"])
    send(ws, {"type": "send", "convId": conv["id"], "kind": "text", "body": "Salom, shanbaga yozilsam bo'ladimi?"})
    note = wait_sent(lambda m: str(m["chat_id"]) == "333" and "💬" in m["text"])
    assert "Zarina" in note["text"] and "shanbaga" in note["text"]
    assert "https://mirra.example/#chat" in note["text"]
    ws.close()
