from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import limiter
from ..i18n import t
from ..services import ValidationError
from ..services.auth import REGIONS, authenticate, change_password, register_user

bp = Blueprint("auth", __name__)


def _safe_next(default: str) -> str:
    target = request.args.get("next") or request.form.get("next") or ""
    return target if target.startswith("/") and not target.startswith("//") else default


@bp.route("/royxat", methods=["GET", "POST"])
@limiter.limit("10 per hour", methods=["POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    errors, form = {}, {}
    if request.method == "POST":
        form = request.form
        try:
            user = register_user(
                name=form.get("name"), phone=form.get("phone"),
                password=form.get("password"), password2=form.get("password2"),
                region=form.get("region"), consent=form.get("consent") == "yes",
            )
        except ValidationError as exc:
            errors = exc.errors
        else:
            session.clear()
            login_user(user, remember=True)
            flash(t("flash.welcome", name=user.name), "success")
            return redirect(url_for("main.index"))
    return render_template("auth/register.html", errors=errors, form=form, regions=REGIONS), (
        400 if errors else 200
    )


@bp.route("/", methods=["GET", "POST"])
@limiter.limit("10 per minute;50 per hour", methods=["POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    error = None
    if request.method == "POST":
        user = authenticate(request.form.get("phone"), request.form.get("password"))
        if user:
            next_url = _safe_next(url_for("main.index"))
            session.clear()  # prevent session fixation
            login_user(user, remember=request.form.get("remember") == "yes")
            return redirect(next_url)
        error = "err.login"
    return render_template("auth/login.html", error=error), (401 if error else 200)


@bp.post("/chiqish")
@login_required
def logout():
    logout_user()
    session.clear()
    return redirect(url_for("main.index"))


@bp.route("/parol", methods=["GET", "POST"])
@login_required
@limiter.limit("10 per hour", methods=["POST"])
def password():
    errors = {}
    if request.method == "POST":
        try:
            change_password(current_user, current=request.form.get("current"),
                            new=request.form.get("password"), new2=request.form.get("password2"))
        except ValidationError as exc:
            errors = exc.errors
        else:
            login_user(current_user._get_current_object(), remember=True)  # re-issue the login with the new session version
            flash(t("flash.password_changed"), "success")
            return redirect(url_for("main.index"))
    return render_template("auth/password.html", errors=errors, forced=current_user.must_change_password), (
        400 if errors else 200
    )


ALLOWED_WHILE_FORCED = {"auth.password", "auth.logout", "static", "main.service_worker", "main.manifest",
                        "main.healthz", "main.set_language"}


@bp.before_app_request
def force_password_change():
    if (current_user.is_authenticated and current_user.must_change_password
            and request.endpoint not in ALLOWED_WHILE_FORCED):
        return redirect(url_for("auth.password"))
