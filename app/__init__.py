"""Women UZ - application factory."""
import logging
import os

import click
from flask import Flask, render_template, request
from sqlalchemy import select

from .config import CONFIGS
from .extensions import csrf, db, limiter, login_manager, migrate
from .i18n import current_language, t
from .security import apply_security_headers


def create_app(config_name: str | None = None) -> Flask:
    config_name = config_name or os.environ.get("APP_ENV", "development")
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(CONFIGS[config_name])

    if config_name == "production" and app.config["SECRET_KEY"] in ("", "dev-only-change-me"):
        raise RuntimeError("SECRET_KEY environment variable must be set in production.")

    if app.config.get("PROXY_COUNT"):
        from werkzeug.middleware.proxy_fix import ProxyFix

        n = app.config["PROXY_COUNT"]
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=n, x_proto=n, x_host=n)

    os.makedirs(app.instance_path, exist_ok=True)
    _configure_logging(app)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    limiter.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = None

    from . import models

    @login_manager.user_loader
    def load_user(user_id):
        uid, _, version = str(user_id).partition(".")
        if not uid.isdigit():
            return None
        user = db.session.get(models.User, int(uid))
        if user is None or str(user.session_version or 1) != (version or "1"):
            return None  # password was changed or reset: this old login is no longer valid
        return user

    from .blueprints.academy import bp as academy_bp
    from .blueprints.admin import bp as admin_bp
    from .blueprints.ai import bp as ai_bp
    from .blueprints.auth import bp as auth_bp
    from .blueprints.calculator import bp as calc_bp
    from .blueprints.mahalla import bp as mahalla_bp
    from .blueprints.opportunities import bp as opp_bp
    from .blueprints.studio import bp as studio_bp
    from .blueprints.telegram import bp as telegram_bp
    from .blueprints.main import bp as main_bp
    from .blueprints.orders import bp as orders_bp
    from .blueprints.market import bp as market_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/kirish")
    app.register_blueprint(orders_bp, url_prefix="/buyurtmalar")
    app.register_blueprint(market_bp, url_prefix="/bozor")
    app.register_blueprint(calc_bp, url_prefix="/kalkulyator")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(academy_bp, url_prefix="/akademiya")
    app.register_blueprint(ai_bp, url_prefix="/ai")
    app.register_blueprint(opp_bp, url_prefix="/imkoniyatlar")
    app.register_blueprint(mahalla_bp, url_prefix="/mahalla")
    app.register_blueprint(studio_bp, url_prefix="/studiya")
    app.register_blueprint(telegram_bp, url_prefix="/telegram")
    from .blueprints.voice import bp as voice_bp
    app.register_blueprint(voice_bp, url_prefix="/ovoz")

    app.after_request(apply_security_headers)

    from .content.craft_photos import craft_photo
    from .studio.i18n import st, st_svg

    app.add_template_filter(st, "st")
    app.add_template_filter(st_svg, "st_svg")
    from .services.guide import guide_text, hotline_text

    app.add_template_filter(guide_text, "guide_text")
    app.add_template_filter(hotline_text, "hotline_text")
    from .services.guide import render_body

    app.add_template_filter(render_body, "guide_body")
    from .services.market import CRAFT_CATEGORY
    from .services import voice as _voice
    from .services import orders as _orders
    from flask_login import current_user

    @app.context_processor
    def inject_helpers():
        return {
            "t": t,
            "lang": current_language(),
            "pairs": lambda values: [(v, v) for v in values],
            "craft_photo": craft_photo,
            "market_category": CRAFT_CATEGORY.get,
            "voice_stt": _voice.stt_available(),
            "order_matches": lambda: _orders.new_matching_count(current_user),
            "voice_tts": _voice.tts_provider(),
            "som": lambda n: f"{int(n):,}".replace(",", " ") + " so'm",
        }

    _register_static_versions(app)
    _register_error_handlers(app)
    _register_cli(app)
    return app


def _register_static_versions(app: Flask) -> None:
    """Add a content hash to static URLs (?v=...), so a changed CSS/JS file is fetched again
    instead of being served from the browser or the offline (service worker) cache."""
    import hashlib
    import os
    from functools import lru_cache

    @lru_cache(maxsize=512)
    def file_hash(filename: str) -> str | None:
        path = os.path.join(app.static_folder, filename)
        try:
            with open(path, "rb") as fh:
                return hashlib.md5(fh.read(), usedforsecurity=False).hexdigest()[:10]
        except OSError:
            return None

    @app.url_defaults
    def add_static_version(endpoint, values):
        if endpoint == "static" and "filename" in values and "v" not in values:
            v = file_hash(values["filename"])
            if v:
                values["v"] = v


def _configure_logging(app: Flask) -> None:
    # Never log request bodies: they may contain phones or passwords.
    level = logging.DEBUG if app.debug else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def _register_error_handlers(app: Flask) -> None:
    def render_error(code: int):
        def handler(_err):
            if request.path.startswith("/api/") or request.accept_mimetypes.best == "application/json":
                return {"error": t(f"error.{code}.title")}, code
            return render_template("errors/error.html", code=code), code

        return handler

    for code in (400, 401, 403, 404, 405, 413, 429, 500):
        app.register_error_handler(code, render_error(code))


def _register_cli(app: Flask) -> None:
    @app.cli.command("create-admin")
    @click.option("--name", prompt="Ism")
    @click.option("--phone", prompt="Telefon (+998...)")
    @click.password_option(prompt="Parol")
    def create_admin(name, phone, password):
        """Create an admin user, or promote an existing user to admin."""
        from .models import User
        from .services.auth import normalize_phone

        norm = normalize_phone(phone)
        if not norm:
            raise click.BadParameter("Telefon raqam noto'g'ri")
        if len(password) < 8:
            raise click.BadParameter("Parol kamida 8 belgi bo'lsin")
        user = db.session.scalar(select(User).where(User.phone == norm))
        if user is None:
            user = User(name=name, phone=norm)
            db.session.add(user)
        user.role = "admin"
        user.set_password(password)
        db.session.commit()
        click.echo(f"Admin tayyor: {norm}")

    @app.cli.command("ensure-admin")
    def ensure_admin():
        """First admin without a shell (Render free plan): reads ADMIN_PHONE / ADMIN_PASSWORD / ADMIN_NAME.

        Does nothing when the variables are empty. Creates the account only if that phone is not an admin yet,
        and never overwrites an existing password, so it is safe to run on every start.
        """
        import os

        from .models import User
        from .services.auth import normalize_phone

        phone, password = os.environ.get("ADMIN_PHONE", "").strip(), os.environ.get("ADMIN_PASSWORD", "")
        if not phone or not password:
            click.echo("ensure-admin: ADMIN_PHONE/ADMIN_PASSWORD berilmagan, o'tkazib yuborildi")
            return
        norm = normalize_phone(phone)
        if not norm or len(password) < 8:
            click.echo("ensure-admin: telefon noto'g'ri yoki parol 8 belgidan qisqa, o'tkazib yuborildi")
            return
        user = db.session.scalar(select(User).where(User.phone == norm))
        if user is None:
            user = User(name=os.environ.get("ADMIN_NAME", "").strip()[:80] or "Admin", phone=norm, role="admin")
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            click.echo(f"ensure-admin: admin yaratildi ({norm})")
        elif user.role != "admin":
            user.role = "admin"  # an existing account is promoted; its own password stays
            db.session.commit()
            click.echo(f"ensure-admin: {norm} admin qilindi")
        else:
            click.echo("ensure-admin: admin allaqachon bor")

    @app.cli.command("video-texts")
    @click.option("--limit", default=20, show_default=True, help="Bir ishga tushirishda nechta dars")
    @click.option("--pause", default=6.0, show_default=True, help="Darslar orasida kutish (soniya), bepul limit uchun")
    def video_texts(limit, pause):
        """"Videoni o'qing": matni yo'q tasdiqlangan darslar uchun AI matn yozadi (GEMINI_API_KEY kerak)."""
        from .services import video_text
        if not video_text.available():
            click.echo("GEMINI_API_KEY yo'q — matn yaratilmaydi.")
            return
        r = video_text.backfill(limit=limit, pause=pause)
        click.echo(f"Tayyor: {r['done']}, bo'lmadi: {r['failed']}, qoldi: {r['left']}")
        click.echo(f"Holat: {video_text.stats()}")

    @app.cli.command("seed-content")
    def seed_content():
        """Load built-in content: courses, rights guide, hotlines, researched opportunity drafts. Safe to re-run."""
        from .services.academy import seed_academy as run
        from .services.guide import seed_guide
        from .services.opportunities import seed_drafts

        created = run()
        click.echo(f"Qo'shildi: {created['crafts']} kasb, {created['lessons']} dars; "
                   f"tasdiqlandi (eski bazada): {created['approved']} dars")
        g = seed_guide()
        click.echo(f"Huquq va yordam: {g['articles']} maqola, {g['hotlines']} ishonch telefoni")
        click.echo(f"Imkoniyatlar: {seed_drafts()} ta yangi (egasi tasdiqlagan, e'lon qilingan)")

    @app.cli.command("seed-academy")
    def seed_academy():
        """Eski nom — seed-content bilan bir xil."""
        seed_content.callback()

    @app.cli.command("fetch-rss")
    def fetch_rss():
        """Import new items from active RSS feeds as drafts, then archive expired opportunities."""
        from .services.opportunities import archive_expired, import_all_feeds

        for name, n in import_all_feeds().items():
            click.echo(f"{name}: {n} ta yangi qoralama")
        click.echo(f"Arxivga o'tdi: {archive_expired()} ta")

    @app.cli.command("telegram-set-webhook")
    def telegram_set_webhook():
        """Register the bot webhook (needs TELEGRAM_BOT_TOKEN, TELEGRAM_WEBHOOK_SECRET, SITE_URL)."""
        from .services import telegram as tg

        if not (tg.token() and tg.secret() and tg.site_url().startswith("https://")):
            raise click.ClickException("TELEGRAM_BOT_TOKEN, TELEGRAM_WEBHOOK_SECRET va https:// SITE_URL kerak.")
        click.echo(tg.set_webhook())

    @app.cli.command("check-videos")
    def check_videos():
        """Re-check all lesson videos via YouTube oEmbed. Dead ones go back to 'unchecked'."""
        from .services.academy import check_all_videos

        stats = check_all_videos()
        click.echo(f"Ishlaydi: {stats['ok']}, o'chgan: {stats['missing']}, tekshirib bo'lmadi: {stats['error']}")
