from flask import Blueprint, flash, render_template, request
from flask_login import current_user
from sqlalchemy import select

from ..extensions import db, limiter, user_or_ip
from ..i18n import t
from ..models import PRODUCT_CATEGORIES, CalcResult
from ..services import ValidationError, calc_ai
from ..services import market as market_svc
from ..services.calculator import (MAX_ROWS, calculate, items_for_goal, parse_goal, parse_input, parse_materials,
                                   save_result)

bp = Blueprint("calculator", __name__)

DEFAULTS = {
    "material_cost": "60000", "hours_per_item": "3", "hourly_rate": "15000",
    "monthly_overhead": "200000", "items_per_month": "20", "margin_percent": "30",
}


def _saved():
    if not current_user.is_authenticated:
        return []
    return db.session.scalars(
        select(CalcResult).where(CalcResult.user_id == current_user.id)
        .order_by(CalcResult.created_at.desc()).limit(10)
    ).all()


def _rows_from(form) -> list[dict]:
    """Rows to show in the materials table: what the person typed (kept even if one row is wrong)."""
    rows = []
    for i in range(MAX_ROWS):
        name, qty, price = (str(form.get(f"m_{k}_{i}", "")) for k in ("name", "qty", "price"))
        if name or qty or price:
            rows.append({"name": name, "qty": qty, "price": price})
    return rows


def _page(form, errors=None, result=None, rows=None, extra=None, code=200):
    errors = errors or {}
    ctx = {
        "form": form, "errors": errors, "result": result, "saved": _saved(), "rows": rows if rows is not None else _rows_from(form),
        "max_rows": MAX_ROWS, "categories": PRODUCT_CATEGORIES, "ai_available": calc_ai.available(),
        "goal_items": None, "goal": None, "market": None, "ai_draft": None, "material_rows": None, "from_studio": False,
        "row_error": any(k.startswith("m_row_") for k in errors),
    }
    ctx.update(extra or {})
    return render_template("calculator/index.html", **ctx), (400 if errors else code)


@bp.route("/", methods=["GET", "POST"])
def index():
    form, errors, result, extra = dict(DEFAULTS), {}, None, {}
    if request.method == "GET":
        # from Tikuv studiyasi: ?mato=1.35&nom=Ko'ylak — fabric goes in as the first material row
        mato = request.args.get("mato", type=float)
        if mato and 0 < mato <= 100:
            form.update({"m_name_0": t("calc.fabric_row"), "m_qty_0": f"{mato:g}", "m_price_0": "", "turi": "kiyim",
                         "label": (request.args.get("nom") or "")[:80]})
        return _page(form, extra={"from_studio": bool(mato)})
    form = request.form
    try:
        data = parse_input(form)
        goal = parse_goal(form)
    except ValidationError as exc:
        errors = exc.errors
    else:
        result = calculate(data)
        extra["goal"] = goal
        extra["goal_items"] = items_for_goal(goal, result.profit_unit) if goal else None
        extra["market"] = market_svc.price_range(form.get("turi"))
        extra["material_rows"] = parse_materials(form)[0]
        if extra["material_rows"]:  # show the sum of the list in the single "material cost" box too
            form = dict(form.items())
            form["material_cost"] = str(int(data.material_cost))
        if form.get("save") == "yes" and current_user.is_authenticated:
            save_result(current_user, form.get("label"), data, result)
            flash(t("flash.calc_saved"), "success")
    return _page(form, errors, result, extra=extra)


@bp.post("/ai")
@limiter.limit("20 per hour", key_func=user_or_ip)
def ai_draft():
    """Plain sentence -> editable draft of materials and hours. Nothing is calculated by the AI."""
    form = dict(DEFAULTS)
    idea = request.form.get("idea", "")
    form["idea"] = idea[:300]
    try:
        d = calc_ai.draft(idea)
    except ValidationError as exc:
        return _page(form, exc.errors)
    except calc_ai.DraftError as exc:
        flash(t("calc.ai_" + ("not_configured" if exc.code == "not_configured" else "failed")), "error")
        return _page(form)
    for i, row in enumerate(d["rows"]):
        form.update({f"m_name_{i}": row["name"], f"m_qty_{i}": row["qty"], f"m_price_{i}": row["price"]})
    form["hours_per_item"] = d["hours"]
    form["label"] = d["product"]
    return _page(form, extra={"ai_draft": d})
