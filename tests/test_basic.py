import pytest

from app import create_app


def test_healthz(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


@pytest.mark.parametrize("path", ["/", "/buyurtmalar/", "/kalkulyator/", "/maxfiylik", "/oflayn",
                                  "/kirish/", "/kirish/royxat", "/studiya/", "/imkoniyatlar/", "/mahalla/"])
def test_public_pages_render(client, path):
    resp = client.get(path)
    assert resp.status_code == 200
    assert b"Women UZ" in resp.data


def test_unknown_module_404_is_friendly(client):
    resp = client.get("/bolim/yoq")
    assert resp.status_code == 404
    assert "Sahifa topilmadi".encode() in resp.data
    assert b"Traceback" not in resp.data


def test_security_headers(client):
    resp = client.get("/")
    assert "default-src 'self'" in resp.headers["Content-Security-Policy"]
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Frame-Options"] == "DENY"


def test_no_false_promises_anywhere(client):
    """The old prototype promised 'smart contracts' and guaranteed payment. Make sure they're gone."""
    for path in ["/", "/buyurtmalar/"]:
        body = client.get(path).data.decode().lower()
        for phrase in ("smart-shartnoma", "smart shartnoma", "kafolatlangan", "mablag' kafolat"):
            assert phrase not in body


def test_service_worker_and_manifest(client):
    sw = client.get("/sw.js")
    assert sw.status_code == 200
    assert "javascript" in sw.headers["Content-Type"]
    man = client.get("/manifest.webmanifest")
    assert man.status_code == 200


def test_production_requires_secret_key(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    import app.config as cfg
    monkeypatch.setattr(cfg.ProductionConfig, "SECRET_KEY", "dev-only-change-me")
    with pytest.raises(RuntimeError):
        create_app("production")


def test_production_has_debug_off(monkeypatch):
    import app.config as cfg
    monkeypatch.setattr(cfg.ProductionConfig, "SECRET_KEY", "x" * 32)
    monkeypatch.setattr(cfg.ProductionConfig, "SQLALCHEMY_DATABASE_URI", "sqlite:///:memory:")
    app = create_app("production")
    assert app.debug is False
    assert app.config["SESSION_COOKIE_SECURE"] is True


def test_language_switch(client):
    client.post("/til/ru", data={"next": "/"})
    assert "Главная".encode() in client.get("/").data or "Разделы".encode() in client.get("/").data


def test_language_switch_blocks_open_redirect(client):
    resp = client.post("/til/ru", data={"next": "//evil.example"})
    assert resp.headers["Location"] == "/"


def test_database_url_postgres_is_normalized(monkeypatch):
    import app.config as cfg
    monkeypatch.setenv("DATABASE_URL", "postgres://u:p@h:5432/db")
    assert cfg._database_url() == "postgresql+psycopg://u:p@h:5432/db"


def test_private_pages_not_cacheable(client, user):
    from .conftest import login
    login(client)
    for path in ("/ai/", "/kirish/", "/mahalla/panel"):
        assert client.get(path).headers.get("Cache-Control") == "no-store", path
    assert "no-store" not in (client.get("/akademiya/").headers.get("Cache-Control") or "")
