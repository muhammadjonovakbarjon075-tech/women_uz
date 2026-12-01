import json
import os
import random
import socket
import subprocess
import sys
import time

import pytest
import requests
import websocket

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def start_server(tmp, extra_env):
    port = free_port()
    env = {
        **os.environ, "PORT": str(port), "DB_PATH": str(tmp / "test.db"), "UPLOADS_DIR": str(tmp / "uploads"),
        "VAPID_FILE": str(tmp / "vapid.json"), "NO_BROWSER": "1", "TELEGRAM_BOT_TOKEN": "", "ESKIZ_EMAIL": "",
        "PYTHONUNBUFFERED": "1", **extra_env,
    }
    proc = subprocess.Popen([sys.executable, os.path.join(ROOT, "run.py")], env=env, cwd=ROOT,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    end = time.time() + 15
    while time.time() < end:
        line = proc.stdout.readline()
        if "MIRRA serveri" in line:
            break
        if proc.poll() is not None:
            raise RuntimeError("server ishga tushmadi: " + proc.stdout.read())
    else:
        proc.kill()
        raise RuntimeError("server ishga tushmadi")
    return proc, port


class Api:
    def __init__(self, port):
        self.port = port
        self.base = f"http://127.0.0.1:{port}"

    def __call__(self, path, method="GET", body=None, token=None, headers=None):
        h = dict(headers or {})
        if token:
            h["authorization"] = f"Bearer {token}"
        kw = {}
        if isinstance(body, (dict, list)):
            kw["json"] = body
        elif body is not None:
            kw["data"] = body
        r = requests.request(method, self.base + path, headers=h, timeout=10, **kw)
        try:
            data = r.json()
        except ValueError:
            data = {}
        return r.status_code, data

    def raw(self, path):
        return requests.get(self.base + path, timeout=10)

    def ws(self, token):
        w = websocket.create_connection(f"ws://127.0.0.1:{self.port}/ws?token={token}", timeout=5)
        w.queue = []
        return w


def wait_for(ws, pred, timeout=3.0):
    end = time.time() + timeout
    while True:
        for i, e in enumerate(ws.queue):
            if pred(e):
                return ws.queue.pop(i)
        left = end - time.time()
        if left <= 0:
            raise AssertionError("kutilgan WS hodisa kelmadi")
        ws.settimeout(left)
        try:
            ws.queue.append(json.loads(ws.recv()))
        except websocket.WebSocketTimeoutException:
            raise AssertionError("kutilgan WS hodisa kelmadi") from None


def drain(ws, seconds=0.3):
    end = time.time() + seconds
    while time.time() < end:
        ws.settimeout(max(0.01, end - time.time()))
        try:
            ws.queue.append(json.loads(ws.recv()))
        except (websocket.WebSocketTimeoutException, ValueError):
            break


def send(ws, obj):
    ws.send(obj if isinstance(obj, str) else json.dumps(obj))


@pytest.fixture(scope="module")
def rnd():
    return random.Random()
