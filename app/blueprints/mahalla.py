from flask import Blueprint, Response, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db, limiter
from ..i18n import t
from ..models import Mahalla, MahallaMessage, MahallaPost
from ..security import role_required
from ..services import ValidationError
from ..services import mahalla as svc
from ..services.auth import REGIONS
from ..services.places import DISTRICTS

bp = Blueprint("mahalla", __name__)


@bp.get("/")
def index():
    region, district, q = request.args.get("hudud"), request.args.get("tuman"), request.args.get("q")
    if current_user.is_authenticated and current_user.mahalla_id and not (region or district or q) \
            and request.args.get("tanlash") != "1":
        return redirect(url_for("mahalla.page", mahalla_id=current_user.mahalla_id))
    results = svc.find(region, district, q) if (region or q) else []
    return render_template(
        "mahalla/index.html", regions=REGIONS, region=region, district=district, q=q or "",
        districts=svc.districts(region) if region else [], results=results, all_districts=DISTRICTS,
    )


@bp.get("/<int:mahalla_id>")
def page(mahalla_id):
    m = db.session.get(Mahalla, mahalla_id) or abort(404)
    return render_template(
        "mahalla/page.html", m=m, faol=svc.faol_of(m), posts=svc.visible_posts(m), topics=svc.TOPICS,
        errors={}, form={},
    )


@bp.post("/<int:mahalla_id>/meniki")
@login_required
def set_home(mahalla_id):
    m = db.session.get(Mahalla, mahalla_id) or abort(404)
    try:
        svc.set_home(current_user, m)
    except ValidationError as exc:
        flash(t(next(iter(exc.errors.values()))), "error")
    else:
        flash(t("mfy.home_set"), "success")
    return redirect(url_for("mahalla.page", mahalla_id=m.id))


@bp.post("/<int:mahalla_id>/xabar")
@login_required
@limiter.limit("5 per day")
def message(mahalla_id):
    m = db.session.get(Mahalla, mahalla_id) or abort(404)
    try:
        svc.send_message(current_user, m, topic=request.form.get("topic"), text=request.form.get("text"),
                         share_phone=request.form.get("share_phone") == "yes")
    except ValidationError as exc:
        return render_template(
            "mahalla/page.html", m=m, faol=svc.faol_of(m), posts=svc.visible_posts(m), topics=svc.TOPICS,
            errors=exc.errors, form=request.form,
        ), 400
    flash(t("mfy.sent"), "success")
    return redirect(url_for("mahalla.page", mahalla_id=m.id))


# ---------------------------------------------------------------- faol panel

def _faol_or_403():
    if current_user.role != "mfy_admin" or not current_user.mahalla_id:
        abort(403)
    return db.session.get(Mahalla, current_user.mahalla_id)


@bp.route("/panel", methods=["GET", "POST"])
@role_required("mfy_admin")
def panel():
    m = _faol_or_403()
    errors, form = {}, {}
    if request.method == "POST":
        form = request.form
        try:
            svc.create_post(current_user, title=form.get("title"), body=form.get("body"), deadline=form.get("deadline"))
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash(t("mfy.post_created"), "success")
            return redirect(url_for("mahalla.panel"))
    return render_template("mahalla/panel.html", m=m, messages=svc.inbox(current_user), posts=m.posts,
                           errors=errors, form=form, topics=svc.TOPICS), (400 if errors else 200)


@bp.post("/panel/xabar/<int:msg_id>/oqildi")
@role_required("mfy_admin")
def mark_read(msg_id):
    _faol_or_403()
    msg = db.session.get(MahallaMessage, msg_id) or abort(404)
    if msg.mahalla_id != current_user.mahalla_id:
        abort(404)
    msg.is_read = True
    db.session.commit()
    return redirect(url_for("mahalla.panel") + f"#msg-{msg.id}")


@bp.post("/panel/elon/<int:post_id>/ochirish")
@role_required("mfy_admin")
def delete_post(post_id):
    _faol_or_403()
    post = db.session.get(MahallaPost, post_id) or abort(404)
    if post.mahalla_id != current_user.mahalla_id:
        abort(404)
    db.session.delete(post)
    db.session.commit()
    flash(t("flash.deleted"), "success")
    return redirect(url_for("mahalla.panel"))


@bp.route("/panel/profil", methods=["GET", "POST"])
@role_required("mfy_admin")
def faol_profile():
    _faol_or_403()
    errors = {}
    if request.method == "POST":
        try:
            svc.update_faol_profile(current_user, public=request.form.get("public") == "yes",
                                    telegram_url=request.form.get("telegram_url"),
                                    show_telegram=request.form.get("show_telegram") == "yes")
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash(t("flash.saved"), "success")
            return redirect(url_for("mahalla.panel"))
    return render_template("mahalla/faol_profile.html", errors=errors), (400 if errors else 200)


# ---------------------------------------------------------------- admin

@bp.route("/admin", methods=["GET", "POST"])
@role_required("admin")
def admin():
    errors, form = {}, {}
    if request.method == "POST":
        form = request.form
        try:
            svc.add_mahalla(name=form.get("name"), region=form.get("region"), district=form.get("district"),
                            phone=form.get("phone"), address=form.get("address"))
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash(t("flash.saved"), "success")
            return redirect(url_for("mahalla.admin", hudud=form.get("region")))
    region = request.args.get("hudud") or form.get("region")
    items = svc.find(region, request.args.get("tuman"), request.args.get("q"), limit=300)
    faols = {m.id: svc.faol_of(m) for m in items}
    form_region = form.get("region") or region
    return render_template("mahalla/admin.html", items=items, faols=faols, regions=REGIONS, region=region,
                           districts=svc.districts(form_region) if form_region else [], all_districts=DISTRICTS,
                           errors=errors, form=form), (400 if errors else 200)


@bp.get("/admin/namuna.csv")
@role_required("admin")
def admin_csv_template():
    """Ready-to-fill CSV: the header and every region/district from the built-in list, names left empty."""
    import csv
    import io

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["name", "region", "district", "phone", "address"])
    for region in REGIONS:
        for district in DISTRICTS.get(region, ()):
            w.writerow(["", region, district, "", ""])
    data = "\ufeff" + buf.getvalue()  # BOM so Excel opens Uzbek letters correctly
    return Response(data, mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=mahallalar_namuna.csv"})


@bp.post("/admin/csv")
@role_required("admin")
def admin_csv():
    upload = request.files.get("file")
    if not upload:
        flash(t("err.csv_header"), "error")
        return redirect(url_for("mahalla.admin"))
    try:
        stats = svc.import_csv(upload.read())
    except ValidationError as exc:
        flash(t(next(iter(exc.errors.values()))), "error")
    else:
        flash(t("mfy.csv_done", **stats), "success")
    return redirect(url_for("mahalla.admin"))


@bp.post("/admin/<int:mahalla_id>/aloqa")
@role_required("admin")
def admin_contact(mahalla_id):
    m = db.session.get(Mahalla, mahalla_id) or abort(404)
    try:
        svc.update_contact(m, phone=request.form.get("phone"), address=request.form.get("address"))
    except ValidationError as exc:
        for key in exc.errors.values():
            flash(t(key), "error")
    else:
        flash(t("flash.saved"), "success")
    return redirect(url_for("mahalla.admin", hudud=m.region) + f"#m-{m.id}")


@bp.post("/admin/<int:mahalla_id>/faol")
@role_required("admin")
def admin_faol(mahalla_id):
    m = db.session.get(Mahalla, mahalla_id) or abort(404)
    try:
        if request.form.get("action") == "remove":
            svc.remove_faol(m)
        else:
            svc.assign_faol(m, request.form.get("phone", ""))
    except ValidationError as exc:
        flash(t(next(iter(exc.errors.values()))), "error")
    else:
        flash(t("flash.saved"), "success")
    return redirect(url_for("mahalla.admin", hudud=m.region))


# ---------------------------------------------------------------- Huquq va yordam (rights & support guide)

from ..models import GUIDE_CATEGORIES, GuideArticle, Hotline  # noqa: E402
from ..services import guide as guide_svc  # noqa: E402


@bp.get("/huquq")
def guide():
    category = request.args.get("bolim")
    q = request.args.get("q", "")
    return render_template("mahalla/guide.html", articles=guide_svc.public_articles(category, q),
                           hotlines=guide_svc.hotlines(), categories=GUIDE_CATEGORIES, category=category, q=q)


@bp.get("/huquq/<slug>")
def guide_article(slug):
    article = db.session.scalar(db.select(GuideArticle).where(GuideArticle.slug == slug))
    if article is None or (not article.published and not (current_user.is_authenticated and current_user.has_role("admin"))):
        abort(404)
    related = [a for a in guide_svc.public_articles(article.category) if a.id != article.id][:3]
    return render_template("mahalla/guide_article.html", a=article, body=guide_svc.render_body(guide_svc.guide_text(article, "body")),
                           hotlines=guide_svc.hotlines(), related=related)


@bp.route("/admin/huquq", methods=["GET", "POST"])
@role_required("admin")
def guide_admin():
    errors = {}
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add_hotline":
            try:
                guide_svc.save_hotline(request.form)
            except ValidationError as exc:
                errors = exc.errors
            else:
                flash(t("flash.saved"), "success")
                return redirect(url_for("mahalla.guide_admin"))
        elif action in ("toggle_hotline", "delete_hotline"):
            h = db.session.get(Hotline, request.form.get("id", type=int)) or abort(404)
            if action == "toggle_hotline":
                h.active = not h.active
            else:
                db.session.delete(h)
            db.session.commit()
            return redirect(url_for("mahalla.guide_admin"))
    articles = db.session.scalars(db.select(GuideArticle).order_by(GuideArticle.position, GuideArticle.id)).all()
    all_hotlines = db.session.scalars(db.select(Hotline).order_by(Hotline.position)).all()
    return render_template("mahalla/guide_admin.html", articles=articles, hotlines=all_hotlines, errors=errors,
                           form=request.form if errors else {}), (400 if errors else 200)


def _guide_form(article=None, form=None, errors=None, code=200):
    return render_template("mahalla/guide_form.html", a=article, form=form or {}, errors=errors or {},
                           categories=GUIDE_CATEGORIES), code


@bp.route("/admin/huquq/yangi", methods=["GET", "POST"])
@role_required("admin")
def guide_new():
    if request.method == "POST":
        try:
            a = guide_svc.save_article(request.form)
        except ValidationError as exc:
            return _guide_form(form=request.form, errors=exc.errors, code=400)
        flash(t("flash.saved"), "success")
        return redirect(url_for("mahalla.guide_article", slug=a.slug))
    from datetime import date
    return _guide_form(form={"published": "yes", "checked_on": date.today().isoformat()})


@bp.route("/admin/huquq/<int:article_id>", methods=["GET", "POST"])
@role_required("admin")
def guide_edit(article_id):
    a = db.session.get(GuideArticle, article_id) or abort(404)
    if request.method == "POST":
        if request.form.get("action") == "delete":
            db.session.delete(a)
            db.session.commit()
            flash(t("flash.deleted"), "success")
            return redirect(url_for("mahalla.guide_admin"))
        try:
            guide_svc.save_article(request.form, a)
        except ValidationError as exc:
            return _guide_form(a, request.form, exc.errors, 400)
        flash(t("flash.saved"), "success")
        return redirect(url_for("mahalla.guide_article", slug=a.slug))
    form = {"title": a.title, "summary": a.summary, "body": a.body, "category": a.category, "source_name": a.source_name,
            "source_url": a.source_url, "checked_on": a.checked_on.isoformat(), "position": a.position,
            "published": "yes" if a.published else "", "extra_sources": "\n".join(f"{n} | {u}" for n, u in (a.extra_sources or []))}
    return _guide_form(a, form)
