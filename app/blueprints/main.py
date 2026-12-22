from flask import (
    Blueprint, abort, current_app, redirect, render_template, request, send_from_directory,
    session, url_for,
)
from sqlalchemy import select, text

from ..extensions import db, limiter

bp = Blueprint("main", __name__)

# Modules that are planned for later stages. We show an honest "coming soon" page
# instead of fake functionality.
# All planned modules are live now; old "coming soon" links redirect to the real pages.
MOVED = {"akademiya": "academy.index", "ai-maslahatchi": "ai.index", "tikuv-studiyasi": "studio.index",
         "imkoniyatlar": "opportunities.index", "mahalla": "mahalla.index"}
UPCOMING: dict[str, str] = {}


@bp.get("/")
def index():
    from sqlalchemy import func, select

    from ..models import Lesson, Order
    from ..services import academy, guide, market, opportunities

    crafts = [c for c in academy.list_crafts() if academy.guide_info(c) is None]  # mentor guides are not crafts
    lesson_counts = dict(db.session.execute(
        select(Lesson.craft_id, func.count(Lesson.id)).where(Lesson.status == "approved").group_by(Lesson.craft_id)).all())
    stats = {
        "crafts": len(crafts),
        "lessons": sum(lesson_counts.get(c.id, 0) for c in crafts),
        "orders": db.session.scalar(select(func.count(Order.id)).where(Order.status == "open")) or 0,
        "opportunities": opportunities.counts_by_scope()["all"],
        "guide": len(guide.public_articles()),
        "products": market.active_count(),
    }
    return render_template(
        "main/index.html", crafts=crafts, lesson_counts=lesson_counts, stats=stats,
        latest=opportunities.public_list(limit=3), days_left=opportunities.days_left,
        guide_articles=guide.public_articles()[:4], hotlines=guide.hotlines()[:1],
    )


@bp.get("/bolim/<slug>")
def upcoming(slug):
    if slug in MOVED:
        return redirect(url_for(MOVED[slug]))
    key = UPCOMING.get(slug)
    if key is None:
        abort(404)
    return render_template("main/upcoming.html", key=key)


@bp.get("/maxfiylik")
def privacy():
    return render_template("main/privacy.html")


@bp.get("/rasmlar")
def photo_credits():
    from ..content.craft_photos import craft_photo
    from ..models import Craft

    crafts = db.session.scalars(select(Craft).order_by(Craft.position)).all()
    items = [(c, rec) for c in crafts if (rec := craft_photo(c.slug))]
    return render_template("main/credits.html", items=items)


@bp.get("/oflayn")
def offline():
    return render_template("main/offline.html")


@bp.post("/til/<code>")
def set_language(code):
    if code in current_app.config["LANGUAGES"]:
        session["lang"] = code
    target = request.form.get("next") or url_for("main.index")
    # Only allow local redirects.
    if not target.startswith("/") or target.startswith("//"):
        target = url_for("main.index")
    return redirect(target)


@bp.get("/healthz")
@limiter.exempt
def healthz():
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001 - report unhealthy without leaking details
        current_app.logger.exception("healthz: database check failed")
        return {"status": "error", "db": "unavailable"}, 503
    return {"status": "ok"}


@bp.get("/sw.js")
def service_worker():
    # Served from the root so its scope covers the whole site.
    resp = send_from_directory(current_app.static_folder, "js/sw.js", mimetype="application/javascript")
    resp.headers["Cache-Control"] = "no-cache"
    return resp


@bp.get("/robots.txt")
@limiter.exempt
def robots():
    lines = ["User-agent: *", "Disallow: /admin", "Disallow: /kirish", "Disallow: /ai/",
             "Disallow: /bozor/yangi", "Disallow: /bozor/mening", "Disallow: /mahalla/panel",
             "Disallow: /mahalla/admin", "Disallow: /akademiya/usta",
             f"Sitemap: {url_for('main.sitemap', _external=True)}"]
    return current_app.response_class("\n".join(lines) + "\n", mimetype="text/plain")


@bp.get("/sitemap.xml")
@limiter.exempt
def sitemap():
    from ..models import Craft, GuideArticle

    urls = [url_for(e, _external=True) for e in (
        "main.index", "academy.index", "studio.index", "calculator.index", "market.index", "orders.index",
        "opportunities.index", "mahalla.guide", "mahalla.index", "main.privacy")]
    urls += [url_for("academy.craft", slug=s, _external=True) for s in db.session.scalars(select(Craft.slug))]
    urls += [url_for("mahalla.guide_article", slug=s, _external=True) for s in db.session.scalars(
        select(GuideArticle.slug).where(GuideArticle.published.is_(True)))]
    body = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>'
    return current_app.response_class(xml, mimetype="application/xml")


@bp.get("/manifest.webmanifest")
def manifest():
    return send_from_directory(
        current_app.static_folder, "manifest.webmanifest", mimetype="application/manifest+json"
    )
