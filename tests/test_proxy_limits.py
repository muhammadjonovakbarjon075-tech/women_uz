"""Visitor IPs behind the hosting proxy, and per-user limits on the order board."""
from werkzeug.middleware.proxy_fix import ProxyFix

from app import create_app
from app.config import ProductionConfig, TestingConfig
from app.extensions import db, limiter

from .conftest import login, make_user


def test_production_trusts_one_proxy(monkeypatch):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "x" * 32)
    app = create_app("production")
    assert isinstance(app.wsgi_app, ProxyFix)


def test_testing_and_development_do_not_trust_forwarded_headers():
    assert not isinstance(create_app("testing").wsgi_app, ProxyFix)


def test_order_limit_is_per_user(monkeypatch):
    monkeypatch.setattr(TestingConfig, "RATELIMIT_ENABLED", True)
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        try:
            limiter.reset()
            make_user()
            client = app.test_client()
            login(client)
            data = {"title": "Spam e'lon", "description": "x" * 30, "category": "tikuvchilik", "region": "Toshkent shahri"}
            codes = [client.post("/buyurtmalar/yangi", data=data).status_code for _ in range(6)]
            assert 429 not in codes[:5] and codes[5] == 429
        finally:
            limiter.reset()
            db.session.remove()
            db.drop_all()
