from flask import Blueprint, Response, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from ..extensions import db, limiter, user_or_ip
from ..i18n import t
from ..models import ORDER_CATEGORIES, Application, Order, OrderPhoto
from ..services import ValidationError, orders_ai
from ..services import orders as svc
from ..services.auth import REGIONS

bp = Blueprint("orders", __name__)


@bp.get("/")
def index():
    a = request.args
    orders = svc.list_open_orders(category=a.get("turi"), region=a.get("hudud"), budget_from=a.get("dan"),
                                  budget_to=a.get("gacha"), until=a.get("muddat"))
    matches, new_count = [], 0
    if current_user.is_authenticated:
        new_count = svc.new_matching_count(current_user)
        matches = svc.matching_orders(current_user, limit=6)
    return render_template(
        "orders/list.html", orders=orders, categories=ORDER_CATEGORIES, regions=REGIONS,
        selected_category=a.get("turi"), selected_region=a.get("hudud"), args=a, matches=matches, new_count=new_count,
    )


@bp.get("/mos")
@login_required
def matching():
    """Orders that suit the crafts she studied, in her region. Visiting clears the "new" count."""
    new_ids = {o.id for o in svc.matching_orders(current_user, only_new=True)}
    orders = svc.matching_orders(current_user, limit=50)
    has_crafts = bool(svc.user_categories(current_user))
    svc.mark_matches_seen(current_user)
    return render_template("orders/matching.html", orders=orders, new_ids=new_ids, has_crafts=has_crafts)


@bp.route("/yangi", methods=["GET", "POST"])
@login_required
@limiter.limit("20 per day", methods=["POST"])
@limiter.limit("5 per day", methods=["POST"], key_func=user_or_ip)
def new():
    errors, form = {}, {}
    if request.method == "POST":
        form = request.form
        try:
            order = svc.create_order(
                current_user, title=form.get("title"), description=form.get("description"),
                category=form.get("category"), region=form.get("region"),
                budget=form.get("budget"), deadline=form.get("deadline"), photos=request.files.getlist("photos"),
            )
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash(t("flash.order_created"), "success")
            return redirect(url_for("orders.detail", order_id=order.id))
    return render_template(
        "orders/new.html", errors=errors, form=form, categories=ORDER_CATEGORIES, regions=REGIONS,
        ai_available=orders_ai.available(),
    ), (400 if errors else 200)


@bp.post("/ai-tavsif")
@login_required
@limiter.limit("15 per hour", key_func=user_or_ip)
def ai_description():
    f = request.form
    try:
        text = orders_ai.improve(f.get("title", ""), f.get("description", ""), f.get("category", ""))
    except ValidationError as exc:
        return jsonify({"error": t(next(iter(exc.errors.values())))}), 400
    return jsonify({"description": text})


def _detail(order, *, errors=None, form=None, code=200):
    my_application, applications = None, []
    if current_user.is_authenticated:
        my_application = db.session.scalar(
            select(Application).where(Application.order_id == order.id, Application.user_id == current_user.id))
        # Applications (with phone numbers) are private to the order's author - not even admins see them.
        if order.author_id == current_user.id:
            applications = order.applications
    return render_template(
        "orders/detail.html", order=order, my_application=my_application, applications=applications,
        errors=errors or {}, form=form, history=svc.can_see_history(order, current_user),
    ), code


@bp.get("/<int:order_id>")
def detail(order_id):
    return _detail(db.session.get(Order, order_id) or abort(404))


@bp.get("/rasm/<int:photo_id>.webp")
def photo(photo_id):
    ph = db.session.get(OrderPhoto, photo_id) or abort(404)
    resp = Response(ph.webp, mimetype="image/webp")
    resp.headers["Cache-Control"] = "public, max-age=86400, immutable"
    return resp


@bp.post("/<int:order_id>/ariza")
@login_required
@limiter.limit("30 per day")
@limiter.limit("20 per day", key_func=user_or_ip)
def apply(order_id):
    order = db.session.get(Order, order_id) or abort(404)
    try:
        svc.apply_to_order(order, current_user, message=request.form.get("message"))
    except ValidationError as exc:
        return _detail(order, errors=exc.errors, form=request.form, code=400)
    flash(t("flash.applied"), "success")
    return redirect(url_for("orders.detail", order_id=order.id))


def _author_action(order_id, action, message):
    order = db.session.get(Order, order_id) or abort(404)
    try:
        action(order)
    except PermissionError:
        abort(403)
    except ValidationError as exc:
        flash(t(next(iter(exc.errors.values()))), "error")
    else:
        flash(t(message), "success")
    return redirect(url_for("orders.detail", order_id=order.id))


@bp.post("/<int:order_id>/yopish")
@login_required
def close(order_id):
    return _author_action(order_id, lambda o: svc.close_order(o, current_user), "flash.order_closed")


@bp.post("/<int:order_id>/tanlash")
@login_required
def choose(order_id):
    app_id = request.form.get("application", type=int) or 0
    return _author_action(order_id, lambda o: svc.choose(o, current_user, app_id), "orders.flash_chosen")


@bp.post("/<int:order_id>/qaytarish")
@login_required
def unchoose(order_id):
    return _author_action(order_id, lambda o: svc.unchoose(o, current_user), "orders.flash_unchosen")


@bp.post("/<int:order_id>/bajarildi")
@login_required
def done(order_id):
    return _author_action(order_id, lambda o: svc.mark_done(o, current_user), "orders.flash_done")
