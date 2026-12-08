from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from ..extensions import db, limiter, user_or_ip
from ..i18n import t
from ..models import ORDER_CATEGORIES, Application, Order
from ..services import ValidationError
from ..services.auth import REGIONS
from ..services.orders import apply_to_order, close_order, create_order, list_open_orders

bp = Blueprint("orders", __name__)


@bp.get("/")
def index():
    category = request.args.get("turi")
    region = request.args.get("hudud")
    orders = list_open_orders(category=category, region=region)
    return render_template(
        "orders/list.html", orders=orders, categories=ORDER_CATEGORIES, regions=REGIONS,
        selected_category=category, selected_region=region,
    )


@bp.route("/yangi", methods=["GET", "POST"])
@login_required
@limiter.limit("20 per day", methods=["POST"])
@limiter.limit("5 per day", methods=["POST"], key_func=user_or_ip)
def new():
    errors, form = {}, {}
    if request.method == "POST":
        form = request.form
        try:
            order = create_order(
                current_user, title=form.get("title"), description=form.get("description"),
                category=form.get("category"), region=form.get("region"),
                budget=form.get("budget"), deadline=form.get("deadline"),
            )
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash(t("flash.order_created"), "success")
            return redirect(url_for("orders.detail", order_id=order.id))
    return render_template(
        "orders/new.html", errors=errors, form=form, categories=ORDER_CATEGORIES, regions=REGIONS
    ), (400 if errors else 200)


@bp.get("/<int:order_id>")
def detail(order_id):
    order = db.session.get(Order, order_id) or abort(404)
    my_application = None
    applications = []
    if current_user.is_authenticated:
        my_application = db.session.scalar(
            select(Application).where(
                Application.order_id == order.id, Application.user_id == current_user.id
            )
        )
        # Applications (with phone numbers) are private to the order's author - not even admins see them.
        if order.author_id == current_user.id:
            applications = order.applications
    return render_template(
        "orders/detail.html", order=order, my_application=my_application,
        applications=applications, errors={},
    )


@bp.post("/<int:order_id>/ariza")
@login_required
@limiter.limit("30 per day")
@limiter.limit("20 per day", key_func=user_or_ip)
def apply(order_id):
    order = db.session.get(Order, order_id) or abort(404)
    try:
        apply_to_order(order, current_user, message=request.form.get("message"))
    except ValidationError as exc:
        return render_template(
            "orders/detail.html", order=order, my_application=None, applications=[],
            errors=exc.errors, form=request.form,
        ), 400
    flash(t("flash.applied"), "success")
    return redirect(url_for("orders.detail", order_id=order.id))


@bp.post("/<int:order_id>/yopish")
@login_required
def close(order_id):
    order = db.session.get(Order, order_id) or abort(404)
    try:
        close_order(order, current_user)
    except PermissionError:
        abort(403)
    flash(t("flash.order_closed"), "success")
    return redirect(url_for("orders.detail", order_id=order.id))
