from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import func, select

from ..extensions import db
from ..i18n import t
from ..models import ROLES, Order, User
from ..security import role_required
from ..services import ValidationError
from ..services.auth import reset_password, set_role

bp = Blueprint("admin", __name__)


@bp.get("/")
@role_required("admin")
def dashboard():
    stats = {
        "users": db.session.scalar(select(func.count(User.id))),
        "orders": db.session.scalar(select(func.count(Order.id))),
        "open_orders": db.session.scalar(select(func.count(Order.id)).where(Order.status == "open")),
    }
    q = (request.args.get("q") or "").strip()[:40]
    stmt = select(User).order_by(User.created_at.desc())
    if q:
        digits = "".join(ch for ch in q if ch.isdigit())
        cond = User.name.ilike(f"%{q}%")
        if digits:
            cond = cond | User.phone.contains(digits)
        stmt = stmt.where(cond)
    users = db.session.scalars(stmt.limit(100)).all()
    return render_template("admin/dashboard.html", stats=stats, users=users, roles=ROLES, q=q)


@bp.post("/foydalanuvchi/<int:user_id>/rol")
@role_required("admin")
def change_role(user_id):
    user = db.session.get(User, user_id) or abort(404)
    if user.id == current_user.id:
        flash(t("flash.cannot_change_own_role"), "error")
        return redirect(url_for("admin.dashboard"))
    try:
        set_role(user, request.form.get("role", ""))
    except ValidationError:
        abort(400)
    flash(t("flash.role_changed"), "success")
    return redirect(url_for("admin.dashboard"))


@bp.post("/foydalanuvchi/<int:user_id>/parol")
@role_required("admin")
def reset_user_password(user_id):
    user = db.session.get(User, user_id) or abort(404)
    if user.id == current_user.id:
        flash(t("flash.reset_own"), "error")
        return redirect(url_for("auth.password"))
    temp = reset_password(user)
    # Shown once, on a no-store page; never put into the flash cookie or logs.
    return render_template("admin/password_reset.html", user=user, temp=temp)


# ---------------------------------------------------------------- content review (Akademiya)

from flask import Response  # noqa: E402

from ..models import LESSON_STATUSES, VIDEO_LANGS, Lesson  # noqa: E402
from ..services import academy as academy_svc  # noqa: E402


@bp.get("/kontent")
@role_required("admin")
def content_review():
    status = request.args.get("holat", "unchecked")
    status = status if status in LESSON_STATUSES else None
    lessons = academy_svc.review_queue(status)
    craft = request.args.get("kasb")
    counts = academy_svc.review_counts()
    if craft:
        lessons = [lesson for lesson in lessons if lesson.craft.slug == craft]
        counts = {}
        for lesson in academy_svc.review_queue(None):
            if lesson.craft.slug == craft:
                counts[lesson.status] = counts.get(lesson.status, 0) + 1
    return render_template("admin/content_review.html", lessons=lessons, status=status,
                           counts=counts, statuses=LESSON_STATUSES,
                           crafts=academy_svc.list_crafts(), craft=craft, langs=VIDEO_LANGS)


@bp.post("/kontent/<int:lesson_id>")
@role_required("admin")
def content_review_action(lesson_id):
    lesson = db.session.get(Lesson, lesson_id) or abort(404)
    try:
        academy_svc.review_lesson(
            lesson, request.form.get("action", ""), note=request.form.get("note"),
            new_video=request.form.get("new_video"), minutes=request.form.get("minutes"),
            video_lang=request.form.get("video_lang"),
        )
    except ValidationError as exc:
        flash(f"#{lesson.id}: " + "; ".join(t(v) for v in exc.errors.values()), "error")
    else:
        flash(f"#{lesson.id}: {t('flash.review_saved')}", "success")
        from flask import current_app
        from ..services import video_text
        if lesson.status == "approved":
            video_text.generate_later(current_app._get_current_object(), lesson.id)
    return redirect(url_for("admin.content_review", holat=request.form.get("back", "unchecked"))
                    + f"#lesson-{lesson.id}")


@bp.get("/kontent.csv")
@role_required("admin")
def content_review_csv():
    status = request.args.get("holat")
    lessons = academy_svc.review_queue(status if status in LESSON_STATUSES else None)
    return Response(academy_svc.export_review_csv(lessons), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="kontent-tekshiruvi.csv"'})


@bp.get("/kasblar")
@role_required("admin")
def crafts():
    crafts = academy_svc.list_crafts()
    counts = {c.id: len(academy_svc.supply_links(c)) for c in crafts}
    return render_template("admin/crafts.html", crafts=crafts, counts=counts)


@bp.post("/kasblar/<slug>/rasm")
@role_required("admin")
def craft_photo_upload(slug):
    craft = academy_svc.get_craft(slug) or abort(404)
    if request.form.get("action") == "remove":
        academy_svc.remove_craft_photo(craft)
        flash(t("crafts.photo_removed"), "success")
    else:
        try:
            academy_svc.set_craft_photo(craft, request.files.get("photo"), request.form.get("credit"))
        except ValidationError as exc:
            for key in exc.errors.values():
                flash(t(key), "error")
        else:
            flash(t("crafts.photo_saved"), "success")
    return redirect(url_for("admin.craft_supplies", slug=slug) + "#rasm")


@bp.route("/kasblar/<slug>", methods=["GET", "POST"])
@role_required("admin")
def craft_supplies(slug):
    from ..models import SupplyLink
    from ..services.auth import REGIONS

    craft = academy_svc.get_craft(slug) or abort(404)
    errors, form = {}, {}
    if request.method == "POST":
        action = request.form.get("action", "add")
        if action == "add":
            form = request.form
            try:
                academy_svc.add_supply_link(craft, request.form)
            except ValidationError as exc:
                errors = exc.errors
            else:
                flash(t("flash.saved"), "success")
                return redirect(url_for("admin.craft_supplies", slug=slug))
        else:
            link = db.session.get(SupplyLink, request.form.get("id", type=int))
            if link is None or link.craft_id != craft.id:
                abort(404)
            if action == "delete":
                db.session.delete(link)
                db.session.commit()
                flash(t("flash.deleted"), "success")
            elif action in ("up", "down"):
                academy_svc.move_supply_link(link, -1 if action == "up" else 1)
            return redirect(url_for("admin.craft_supplies", slug=slug))
    from ..services.places import DISTRICTS, districts_of

    return render_template("admin/craft_supplies.html", craft=craft, links=academy_svc.supply_links(craft),
                           regions=REGIONS, districts=list(districts_of(form.get("region"))),
                           all_districts=DISTRICTS, errors=errors, form=form), (400 if errors else 200)


@bp.post("/kontent/<int:lesson_id>/matn")
@role_required("admin")
def content_video_text(lesson_id):
    """Optional: an admin edits the AI text, or asks for a new draft."""
    from ..services import video_text
    lesson = db.session.get(Lesson, lesson_id) or abort(404)
    if request.form.get("action") == "regenerate":
        if not video_text.available():
            flash(t("vtext.no_key"), "error")
        elif video_text.generate(lesson):
            flash(f"#{lesson.id}: {t('vtext.regenerated')}", "success")
        else:
            flash(f"#{lesson.id}: {t('vtext.failed')}", "error")
    else:
        try:
            video_text.save_by_admin(lesson, request.form.get("video_text", ""), request.form.get("action") == "approve")
            flash(f"#{lesson.id}: {t('flash.review_saved')}", "success")
        except ValidationError as exc:
            flash("; ".join(t(v) for v in exc.errors.values()), "error")
    return redirect(url_for("admin.content_review", holat=request.form.get("back", "approved")) + f"#lesson-{lesson.id}")
