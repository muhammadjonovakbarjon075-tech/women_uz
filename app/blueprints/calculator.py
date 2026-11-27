from flask import Blueprint, flash, render_template, request
from flask_login import current_user
from sqlalchemy import select

from ..extensions import db
from ..i18n import t
from ..models import CalcResult
from ..services import ValidationError
from ..services.calculator import calculate, parse_input, save_result

bp = Blueprint("calculator", __name__)

DEFAULTS = {
    "material_cost": "60000", "hours_per_item": "3", "hourly_rate": "15000",
    "monthly_overhead": "200000", "items_per_month": "20", "margin_percent": "30",
}


@bp.route("/", methods=["GET", "POST"])
def index():
    form, errors, result = dict(DEFAULTS), {}, None
    if request.method == "POST":
        form = request.form
        try:
            data = parse_input(form)
        except ValidationError as exc:
            errors = exc.errors
        else:
            result = calculate(data)
            if form.get("save") == "yes" and current_user.is_authenticated:
                save_result(current_user, form.get("label"), data, result)
                flash(t("flash.calc_saved"), "success")

    saved = []
    if current_user.is_authenticated:
        saved = db.session.scalars(
            select(CalcResult).where(CalcResult.user_id == current_user.id)
            .order_by(CalcResult.created_at.desc()).limit(10)
        ).all()
    return render_template(
        "calculator/index.html", form=form, errors=errors, result=result, saved=saved
    ), (400 if errors else 200)
