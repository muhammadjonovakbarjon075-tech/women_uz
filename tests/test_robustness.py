"""Robustness sweep: every route, for every role, with empty and hostile input, must never answer 5xx.

This does not check business rules (other tests do); it guards against tracebacks reaching users.
"""
import io
import re

import pytest

from app.extensions import db
from app.models import Mahalla, Order, SupplyLink
from app.services import academy as academy_svc

from .conftest import login, make_user

HOSTILE = [
    {},
    {"x": "1"},
    {k: "" for k in ("name", "phone", "password", "title", "body", "description", "url", "region", "district",
                     "category", "budget", "deadline", "message", "text", "topic", "q", "note", "credit")},
    {k: v for k in ("name", "title", "body", "description", "url", "region", "district", "category", "note",
                    "message", "text", "topic", "phone", "password", "new_password", "role", "status", "action",
                    "id", "budget", "deadline", "fabric_width", "bust", "waist", "hip", "material_cost",
                    "hours_per_item", "hourly_rate", "monthly_overhead", "items_per_month", "margin_percent",
                    "label", "telegram_url", "duration", "reason", "video_url", "answer_0", "q0")
     for v in ["<script>alert(1)</script>" + "ж" * 3000]},
    {"budget": "-5", "deadline": "2020-13-45", "fabric_width": "nan", "bust": "inf", "waist": "-1",
     "items_per_month": "0", "margin_percent": "1e999", "id": "abc", "action": "up", "phone": "+998",
     "region": "Noma'lum", "district": "'; DROP TABLE users; --"},
]
GET_QUERIES = ["", "?hudud=%3Cx%3E&tuman=%00&q=" + "a" * 500, "?page=-1&holat=zzz&bolim=x&turi=x&muddat=x",
               "?rod=abc&height=1e9&fabric_width=999", "?profil=999999&suhbat=abc"]

SLUGS = {"slug": ["tikuvchilik", "kuylak", "parda", "fartuk", "huquq-yoq", "yoq"],
         "code": ["ABCDEF", "x"], "filename": ["css/app.css"], "lang": ["uz", "ru", "xx"]}


def _urls(app, rule):
    params = re.findall(r"<(?:(\w+):)?(\w+)>", rule.rule)
    urls = [rule.rule]
    for conv, name in params:
        values = ["1", "999999"] if conv == "int" else SLUGS.get(name, ["tikuvchilik", "x"])
        urls = [u.replace(f"<{conv + ':' if conv else ''}{name}>", v, 1) for u in urls for v in values]
    return urls


@pytest.fixture
def world(app, monkeypatch):
    monkeypatch.setenv("AI_PROVIDERS", "fake")  # exercise the chat stream, not only the "AI disabled" answer
    runner = app.test_cli_runner()
    runner.invoke(args=["seed-content"])
    admin = make_user(phone="+998909998877", role="admin", name="Admin")
    make_user(phone="+998901112233", role="user", name="Malika")
    make_user(phone="+998935550101", role="mfy_admin", name="Faol")
    m = Mahalla(name="Navro'z", region="Samarqand", district="Urgut tumani")
    db.session.add(m)
    db.session.add(Order(title="Maktab formasi", description="20 dona", category="tikuvchilik", region="Samarqand",
                         author_id=admin.id))
    craft = academy_svc.get_craft("tikuvchilik")
    db.session.add(SupplyLink(craft_id=craft.id, title="Mato", url="https://t.me/mato", platform="telegram"))
    db.session.commit()
    return app


@pytest.mark.parametrize("who", ["anon", "user", "admin", "faol"])
def test_no_route_returns_5xx(world, who):
    app = world
    client = app.test_client()
    if who != "anon":
        phone = {"user": "901112233", "admin": "909998877", "faol": "935550101"}[who]
        login(client, phone=phone)
    failures = []
    for rule in app.url_map.iter_rules():
        if rule.endpoint in ("static",) or "chiqish" in rule.rule:
            continue
        for url in _urls(app, rule):
            if "GET" in rule.methods:
                for q in GET_QUERIES:
                    resp = client.get(url + q)
                    if resp.status_code >= 500:
                        failures.append(f"GET {url + q[:40]} -> {resp.status_code}")
            if "POST" in rule.methods:
                for data in HOSTILE:
                    resp = client.post(url, data=dict(data))
                    if resp.status_code >= 500:
                        failures.append(f"POST {url} {sorted(data)[:3]} -> {resp.status_code}")
                resp = client.post(url, data={"file": (io.BytesIO(b"\xff\xfe\x00garbage"), "x.csv"),
                                              "photo": (io.BytesIO(b"not an image"), "x.png")},
                                   content_type="multipart/form-data")
                if resp.status_code >= 500:
                    failures.append(f"POST {url} (files) -> {resp.status_code}")
                for payload in (b"", b"{", b'{"message": 5}', b'{"message": "salom", "conversation_id": "x"}'):
                    resp = client.post(url, data=payload, content_type="application/json")
                    if resp.status_code >= 500:
                        failures.append(f"POST {url} json {payload[:20]!r} -> {resp.status_code}")
    assert not failures, "\n".join(failures[:40])
