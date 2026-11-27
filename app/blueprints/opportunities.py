from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from ..extensions import db
from ..i18n import t
from ..models import OPPORTUNITY_CATEGORIES, Opportunity, RssFeed
from ..security import role_required
from ..services import ValidationError
from ..services import opportunities as svc

bp = Blueprint("opportunities", __name__)


@bp.get("/")
def index():
    category = request.args.get("turi")
    region = request.args.get("hudud")
    when = request.args.get("muddat")
    archived = request.args.get("arxiv") == "1"
    scope = request.args.get("doira") if request.args.get("doira") in ("uz", "jahon") else None
    items = svc.public_list(category=category, region=region, when=when, archived=archived, scope=scope)
    return render_template(
        "opportunities/list.html", items=items, categories=OPPORTUNITY_CATEGORIES, regions=svc.ALL_REGIONS,
        selected={"turi": category, "hudud": region, "muddat": when}, archived=archived, days_left=svc.days_left,
        scope=scope, counts=svc.counts_by_scope(),
    )


@bp.get("/<int:item_id>")
def detail(item_id):
    item = db.session.get(Opportunity, item_id) or abort(404)
    if item.status == "draft" and not (current_user.is_authenticated and current_user.has_role("admin")):
        abort(404)
    return render_template("opportunities/detail.html", item=item, days_left=svc.days_left(item))


# ---------------------------------------------------------------- admin

@bp.get("/admin")
@role_required("admin")
def admin():
    status = request.args.get("holat", "draft")
    return render_template(
        "opportunities/admin.html", items=svc.admin_list(status), status=status,
        feeds=db.session.scalars(db.select(RssFeed).order_by(RssFeed.name)).all(),
        categories=OPPORTUNITY_CATEGORIES, regions=svc.ALL_REGIONS, feed_errors={}, feed_form={},
    )


def _form_page(item=None, form=None, errors=None, code=200):
    return render_template(
        "opportunities/form.html", item=item, form=form or {}, errors=errors or {},
        categories=OPPORTUNITY_CATEGORIES, regions=svc.ALL_REGIONS,
    ), code


def _item_form(item: Opportunity) -> dict:
    return {
        "title": item.title, "summary": item.summary, "category": item.category, "region": item.region,
        "source_name": item.source_name, "source_url": item.source_url, "status": item.status,
        "deadline": item.deadline.isoformat() if item.deadline else "",
        "published_on": item.published_on.isoformat() if item.published_on else "",
    }


@bp.route("/admin/yangi", methods=["GET", "POST"])
@role_required("admin")
def new():
    if request.method == "POST":
        try:
            svc.save_opportunity(request.form, user=current_user)
        except ValidationError as exc:
            return _form_page(form=request.form, errors=exc.errors, code=400)
        flash(t("flash.saved"), "success")
        return redirect(url_for("opportunities.admin", holat=request.form.get("status", "draft")))
    return _form_page(form={"status": "active", "region": "Butun O'zbekiston"})


@bp.route("/admin/<int:item_id>", methods=["GET", "POST"])
@role_required("admin")
def edit(item_id):
    item = db.session.get(Opportunity, item_id) or abort(404)
    if request.method == "POST":
        try:
            svc.save_opportunity(request.form, user=current_user, item=item)
        except ValidationError as exc:
            return _form_page(item, request.form, exc.errors, 400)
        flash(t("flash.saved"), "success")
        return redirect(url_for("opportunities.admin", holat=item.status))
    return _form_page(item, _item_form(item))


@bp.post("/admin/<int:item_id>/holat")
@role_required("admin")
def change_status(item_id):
    item = db.session.get(Opportunity, item_id) or abort(404)
    action = request.form.get("action")
    if action == "delete":
        db.session.delete(item)
        db.session.commit()
        flash(t("flash.deleted"), "success")
    else:
        try:
            svc.set_status(item, action or "")
        except ValidationError as exc:
            flash(t(next(iter(exc.errors.values()))), "error")
        else:
            flash(t("flash.saved"), "success")
    return redirect(url_for("opportunities.admin", holat=request.form.get("back", "draft")))


@bp.post("/admin/rss")
@role_required("admin")
def add_feed():
    try:
        svc.add_feed(request.form)
    except ValidationError as exc:
        return render_template(
            "opportunities/admin.html", items=svc.admin_list("draft"), status="draft",
            feeds=db.session.scalars(db.select(RssFeed).order_by(RssFeed.name)).all(),
            categories=OPPORTUNITY_CATEGORIES, regions=svc.ALL_REGIONS, feed_errors=exc.errors, feed_form=request.form,
        ), 400
    flash(t("flash.saved"), "success")
    return redirect(url_for("opportunities.admin"))


@bp.post("/admin/rss/<int:feed_id>")
@role_required("admin")
def feed_action(feed_id):
    feed = db.session.get(RssFeed, feed_id) or abort(404)
    action = request.form.get("action")
    if action == "fetch":
        n = svc.import_feed(feed)
        if feed.last_error:
            flash(t("opp.feed_failed", error=feed.last_error), "error")
        else:
            flash(t("opp.feed_imported", n=n), "success")
    elif action == "toggle":
        feed.active = not feed.active
        db.session.commit()
    elif action == "delete":
        # Keep already imported entries; just detach them from the feed.
        db.session.execute(db.update(Opportunity).where(Opportunity.feed_id == feed.id).values(feed_id=None))
        db.session.delete(feed)
        db.session.commit()
    return redirect(url_for("opportunities.admin"))
