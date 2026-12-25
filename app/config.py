"""Configuration. Every secret comes from the environment, never from code."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _database_url() -> str:
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        return f"sqlite:///{BASE_DIR / 'instance' / 'women_uz.db'}"
    # Render/Heroku give "postgres://"; SQLAlchemy 2 needs an explicit driver.
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 14

    WTF_CSRF_TIME_LIMIT = None
    # Phone photos are 3-6 MB each; the market form takes up to 3 (the page shrinks them first when it can).
    MAX_CONTENT_LENGTH = 25 * 1024 * 1024
    # Static files have no content hash in their names, so cache briefly; the service worker
    # version (static/js/sw.js) refreshes them after a deploy.
    SEND_FILE_MAX_AGE_DEFAULT = 3600

    RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")
    RATELIMIT_HEADERS_ENABLED = True

    PROXY_COUNT = 0  # number of trusted reverse proxies in front of the app

    DEFAULT_LANGUAGE = "uz"
    LANGUAGES = ("uz", "ru")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    # Render (and most hosts) put one reverse proxy in front of the app. Without trusting it,
    # every visitor looks like the proxy's IP and per-visitor rate limits become site-wide.
    PROXY_COUNT = int(os.environ.get("PROXY_COUNT", "1"))
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    PREFERRED_URL_SCHEME = "https"


class TestingConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    RATELIMIT_ENABLED = False
    VIDEO_TEXT_AUTO = False   # no background Gemini calls in tests


CONFIGS = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
