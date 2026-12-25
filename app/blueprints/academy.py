from flask import (
    Blueprint, Response, abort, flash, redirect, render_template, request, url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import select

from ..extensions import db, limiter, user_or_ip
from ..i18n import t
from ..models import LESSON_LEVELS, VIDEO_LANGS, Craft, Lesson
from ..security import role_required
from ..services import ValidationError
from ..services import academy as svc
from ..services.certificate_pdf import render_certificate

bp = Blueprint("academy", __name__)


@bp.get("/")
def index():
    crafts = svc.list_crafts()
    data, guides = [], []
    for craft in crafts:
        lessons = svc.approved_lessons(craft)
        done = svc.completed_ids(current_user, lessons)
        info = svc.guide_info(craft)
        if info is not None:
            guides.append((craft, lessons, done, info))
        else:
            data.append((craft, lessons, done))
    return render_template("academy/index.html", data=data, guides=guides)


@bp.get("/<slug>")
def craft(slug):
    craft = svc.get_craft(slug) or abort(404)
    lessons = svc.approved_lessons(craft)
    done = svc.completed_ids(current_user, lessons)
    cert = svc.certificate_for(current_user, craft) if current_user.is_authenticated else None
    return render_template(
        "academy/craft.html", craft=craft, lessons=lessons, done=done,
        next_lesson=svc.next_lesson(lessons, done), cert=cert, levels=LESSON_LEVELS,
        supplies=svc.supply_links(craft), guide=svc.guide_info(craft),
    )


@bp.get("/<slug>/tashqi-havola/<int:link_id>")
def supplies(slug, link_id):
    """Interstitial warning before leaving the platform for a seller's channel or shop."""
    from ..models import SupplyLink

    craft = svc.get_craft(slug) or abort(404)
    link = db.session.get(SupplyLink, link_id)
    if link is None or link.craft_id != craft.id:
        abort(404)
    return render_template("academy/supplies.html", craft=craft, link=link)


def _lesson_or_404(slug, lesson_id) -> Lesson:
    craft = svc.get_craft(slug) or abort(404)
    lesson = db.session.get(Lesson, lesson_id)
    if lesson is None or lesson.craft_id != craft.id:
        abort(404)
    # Unapproved lessons are visible only to admins and to their own author.
    if lesson.status != "approved":
        allowed = current_user.is_authenticated and (
            current_user.has_role("admin") or lesson.author_id == current_user.id)
        if not allowed:
            abort(404)
    return lesson


@bp.route("/<slug>/dars/<int:lesson_id>", methods=["GET", "POST"])
def lesson(slug, lesson_id):
    lesson = _lesson_or_404(slug, lesson_id)
    lessons = svc.approved_lessons(lesson.craft)
    done = svc.completed_ids(current_user, lessons)
    idx = next((i for i, item in enumerate(lessons) if item.id == lesson.id), None)
    prev_l = lessons[idx - 1] if idx not in (None, 0) else None
    next_l = lessons[idx + 1] if idx is not None and idx + 1 < len(lessons) else None

    quiz_result = None
    if request.method == "POST":
        if not current_user.is_authenticated:
            return redirect(url_for("auth.login", next=request.path))
        score, total, results = svc.grade_quiz(lesson, request.form)
        ok = svc.passed(score, total)
        if ok and lesson.status == "approved":
            svc.record_completion(current_user, lesson, score, total)
            done.add(lesson.id)
        quiz_result = {"score": score, "total": total, "results": results, "passed": ok,
                       "answers": {k: v for k, v in request.form.items()}}

    all_done = bool(lessons) and len(done) >= len(lessons)
    return render_template(
        "academy/lesson.html", lesson=lesson, craft=lesson.craft, lessons=lessons, done=done,
        supplies=svc.supply_links(lesson.craft),
        prev_l=prev_l, next_l=next_l, quiz_result=quiz_result, all_done=all_done,
        position=(idx + 1) if idx is not None else None,
    )


@bp.post("/<slug>/dars/<int:lesson_id>/matn-xato")
@limiter.limit("10 per hour", key_func=user_or_ip)
def video_text_report(slug, lesson_id):
    from ..services import video_text
    lesson = _lesson_or_404(slug, lesson_id)
    video_text.report(lesson)
    flash(t("vtext.reported"), "success")
    return redirect(url_for("academy.lesson", slug=slug, lesson_id=lesson.id) + "#video-text")


@bp.post("/<slug>/sertifikat")
@login_required
def issue(slug):
    craft = svc.get_craft(slug) or abort(404)
    try:
        cert = svc.issue_certificate(current_user, craft)
    except ValidationError:
        flash(t("err.cert_incomplete"), "error")
        return redirect(url_for("academy.craft", slug=slug))
    return redirect(url_for("academy.certificate", code=cert.code))


@bp.get("/sertifikat/<code>")
@limiter.limit("60 per hour")
def certificate(code):
    cert = svc.get_certificate(code) or abort(404)
    return render_template("academy/certificate.html", cert=cert)


@bp.get("/sertifikat/<code>.pdf")
@limiter.limit("30 per hour")
def certificate_pdf(code):
    cert = svc.get_certificate(code) or abort(404)
    pdf = render_certificate(cert, url_for("academy.certificate", code=cert.code, _external=True))
    return Response(pdf, mimetype="application/pdf", headers={
        "Content-Disposition": f'inline; filename="women-uz-sertifikat-{cert.code}.pdf"'})


# ---------------------------------------------------------------- masters (usta)

@bp.get("/usta/")
@role_required("usta")
def master_home():
    return render_template("academy/master_home.html", lessons=svc.lessons_by_author(current_user))


def _master_form(lesson=None, form=None, errors=None, status=200):
    return render_template(
        "academy/master_form.html", lesson=lesson, form=form or {}, errors=errors or {},
        crafts=svc.list_crafts(), levels=LESSON_LEVELS, langs=VIDEO_LANGS,
    ), status


def _lesson_form_data(lesson: Lesson) -> dict:
    data = {"craft": lesson.craft.slug, "title": lesson.title, "theory": lesson.theory, "task": lesson.task,
            "level": lesson.level, "video": lesson.youtube_id or "", "video_lang": lesson.video_lang or ""}
    for i, q in enumerate(lesson.questions):
        data[f"q{i}_text"] = q.text
        data[f"q{i}_correct"] = str(q.correct)
        for j, opt in enumerate(q.options):
            data[f"q{i}_opt{j}"] = opt
    return data


@bp.route("/usta/yangi", methods=["GET", "POST"])
@role_required("usta")
@limiter.limit("20 per day", methods=["POST"])
def master_new():
    if request.method == "POST":
        try:
            svc.save_lesson(current_user, request.form)
        except ValidationError as exc:
            return _master_form(form=request.form, errors=exc.errors, status=400)
        flash(t("flash.lesson_sent"), "success")
        return redirect(url_for("academy.master_home"))
    return _master_form(form={"craft": request.args.get("kasb", "")})


@bp.route("/usta/<int:lesson_id>", methods=["GET", "POST"])
@role_required("usta")
def master_edit(lesson_id):
    lesson = db.session.get(Lesson, lesson_id) or abort(404)
    if lesson.author_id != current_user.id:
        abort(403)  # masters edit only their own lessons (admins use the review page)
    if request.method == "POST":
        try:
            svc.save_lesson(current_user, request.form, lesson)
        except ValidationError as exc:
            return _master_form(lesson, request.form, exc.errors, 400)
        flash(t("flash.lesson_sent"), "success")
        return redirect(url_for("academy.master_home"))
    return _master_form(lesson, _lesson_form_data(lesson))


@bp.route("/usta/profil", methods=["GET", "POST"])
@role_required("usta")
def master_profile():
    errors = {}
    if request.method == "POST":
        url = (request.form.get("telegram_url") or "").strip()
        show = request.form.get("show_telegram") == "yes"
        if url and not (url.startswith("https://t.me/") and 14 <= len(url) <= 120 and " " not in url):
            errors["telegram_url"] = "err.telegram_url"
        else:
            current_user.telegram_url = url or None
            current_user.show_telegram = show and bool(url)
            db.session.commit()
            flash(t("flash.saved"), "success")
            return redirect(url_for("academy.master_home"))
    return render_template("academy/master_profile.html", errors=errors), (400 if errors else 200)


@bp.get("/<slug>/rasm.webp")
def craft_photo(slug):
    """Admin-uploaded cover photo. URLs carry ?v=<version>, so browsers may cache them for a long time."""
    from flask import Response

    craft = db.session.scalar(select(Craft).where(Craft.slug == slug))
    if craft is None or not craft.photo_version or not craft.photo_webp:
        abort(404)
    resp = Response(craft.photo_webp, mimetype="image/webp")
    resp.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    return resp
