from flask import Blueprint, Response, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db, limiter, user_or_ip
from ..i18n import t
from ..models import DELIVERY_OPTIONS, PRODUCT_CATEGORIES, REPORT_REASONS, Product, ProductPhoto
from ..services import ValidationError
from ..services import market as svc
from ..services.auth import REGIONS
from ..services.places import DISTRICTS, districts_of

bp = Blueprint("market", __name__)


def _get(product_id) -> Product:
    product = db.session.get(Product, product_id)
    if product is None or not svc.visible_to(product, current_user):
        abort(404)
    return product


def _form_page(template, product=None, form=None, errors=None, status=200):
    region = (form or {}).get("region") or (product.region if product else None) or \
        (current_user.region if current_user.is_authenticated else None)
    return render_template(
        template, product=product, form=form or {}, errors=errors or {}, categories=PRODUCT_CATEGORIES,
        deliveries=DELIVERY_OPTIONS, regions=REGIONS, districts=districts_of(region), all_districts=DISTRICTS,
        max_photos=svc.MAX_PHOTOS,
    ), status


@bp.get("/")
def index():
    args = request.args
    try:
        page = int(args.get("sahifa", 1))
    except ValueError:
        page = 1
    sort = args.get("tartib") if args.get("tartib") in svc.SORTS else "yangi"
    items, total = svc.search(category=args.get("turi"), region=args.get("hudud"), q=args.get("q"),
                              price_from=args.get("narx_dan"), price_to=args.get("narx_gacha"), sort=sort, page=page)
    pages = max(1, -(-total // svc.PER_PAGE))
    return render_template(
        "market/list.html", items=items, total=total, page=min(page, pages), pages=pages, sort=sort,
        categories=PRODUCT_CATEGORIES, regions=REGIONS, sorts=svc.SORTS, args=args,
    )


@bp.route("/yangi", methods=["GET", "POST"])
@login_required
@limiter.limit("30 per day", methods=["POST"])
@limiter.limit("10 per day", methods=["POST"], key_func=user_or_ip)
def new():
    if request.method == "POST":
        try:
            product = svc.create_product(current_user, request.form, request.files.getlist("photos"))
        except ValidationError as exc:
            return _form_page("market/form.html", form=request.form, errors=exc.errors, status=400)
        flash(t("market.flash_created"), "success")
        return redirect(url_for("market.detail", product_id=product.id))
    return _form_page("market/form.html", form=svc.prefill(request.args))


@bp.get("/<int:product_id>")
def detail(product_id):
    product = _get(product_id)
    reported = False
    if current_user.is_authenticated:
        reported = any(r.user_id == current_user.id for r in product.reports)
    same_seller, similar = svc.related(product) if product.status != "hidden" else ([], [])
    return render_template(
        "market/detail.html", product=product, own=svc.can_manage(product, current_user), reported=reported,
        reasons=REPORT_REASONS, errors={}, same_seller=same_seller, similar=similar,
    )


@bp.route("/<int:product_id>/tahrir", methods=["GET", "POST"])
@login_required
@limiter.limit("60 per hour", methods=["POST"])
def edit(product_id):
    product = _get(product_id)
    if not svc.can_manage(product, current_user):
        abort(403)
    if request.method == "POST":
        try:
            svc.update_product(product, request.form, request.files.getlist("photos"))
        except ValidationError as exc:
            return _form_page("market/form.html", product=product, form=request.form, errors=exc.errors, status=400)
        flash(t("market.flash_saved"), "success")
        return redirect(url_for("market.detail", product_id=product.id))
    form = {"title": product.title, "description": product.description, "category": product.category,
            "price": str(product.price), "region": product.region, "district": product.district or "",
            "delivery": product.delivery, "telegram": product.telegram or "", "show_phone": "1" if product.show_phone else ""}
    return _form_page("market/form.html", product=product, form=form)


@bp.post("/<int:product_id>/sotildi")
@login_required
def sold(product_id):
    product = _get(product_id)
    try:
        svc.set_sold(product, current_user, request.form.get("sold") == "1")
    except PermissionError:
        abort(403)
    flash(t("market.flash_status"), "success")
    return redirect(url_for("market.detail", product_id=product.id))


@bp.post("/<int:product_id>/ochirish")
@login_required
def delete(product_id):
    product = _get(product_id)
    try:
        svc.delete_product(product, current_user)
    except PermissionError:
        abort(403)
    flash(t("market.flash_deleted"), "success")
    return redirect(url_for("market.mine"))


@bp.post("/<int:product_id>/shikoyat")
@login_required
@limiter.limit("10 per day", key_func=user_or_ip)
def report(product_id):
    product = _get(product_id)
    try:
        svc.report_product(product, current_user, request.form.get("reason"), request.form.get("note"))
    except ValidationError as exc:
        return render_template(
            "market/detail.html", product=product, own=svc.can_manage(product, current_user), reported=False,
            reasons=REPORT_REASONS, errors=exc.errors, same_seller=[], similar=[],
        ), 400
    flash(t("market.flash_reported"), "success")
    return redirect(url_for("market.detail", product_id=product.id))


@bp.post("/<int:product_id>/yashirish")
@login_required
def hide(product_id):
    product = db.session.get(Product, product_id) or abort(404)
    try:
        svc.set_hidden(product, current_user, request.form.get("hidden") == "1")
    except PermissionError:
        abort(403)
    flash(t("market.flash_moderated"), "success")
    return redirect(url_for("market.detail", product_id=product.id))


@bp.get("/mening")
@login_required
def mine():
    return render_template("market/mine.html", items=svc.by_seller(current_user))


@bp.get("/shikoyatlar")
@login_required
def reports():
    if not current_user.has_role("admin"):
        abort(403)
    return render_template("market/reports.html", rows=svc.reported_products())


@bp.get("/rasm/<int:photo_id>.webp")
@limiter.exempt
def photo(photo_id):
    ph = db.session.get(ProductPhoto, photo_id)
    if ph is None or not svc.visible_to(ph.product, current_user):
        abort(404)
    resp = Response(ph.webp, mimetype="image/webp")
    # photo ids never change content (edits create new rows), so long caching is safe
    resp.headers["Cache-Control"] = "public, max-age=31536000, immutable" if ph.product.status != "hidden" else "private, no-store"
    return resp
