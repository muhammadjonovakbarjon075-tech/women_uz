import inspect
from pathlib import Path

from flask import Blueprint, Response, abort, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from ..extensions import db, limiter, user_or_ip
from ..i18n import t
from ..models import MeasurementProfile
from ..services import ValidationError
from ..services import style as style_svc
from ..services import wardrobe
from ..studio import garments as G
from ..studio import guides, render
from ..studio import simple as S
from ..studio.i18n import st
from ..studio.formulas import layout as L
from ..studio.formulas import measurements as M
from ..studio.formulas import dress, pants, skirt

bp = Blueprint("studio", __name__)
FONTS = Path(__file__).resolve().parent.parent / "pdf_fonts"


def _garment(slug):
    g = G.GARMENTS.get(slug)
    if g is None:
        abort(404)
    return g


_options = wardrobe.options
_build = wardrobe.build


def _profiles():
    if not current_user.is_authenticated:
        return []
    return db.session.scalars(select(MeasurementProfile).where(MeasurementProfile.user_id == current_user.id)
                              .order_by(MeasurementProfile.created_at.desc())).all()


@bp.get("/")
def index():
    return render_template("studio/index.html", garments=G.GARMENTS, home_items=S.HOME_ITEMS, patterns=S.PATTERNS)


def _simple_project(kind, slug):
    catalog = S.HOME_ITEMS if kind == "uy" else S.PATTERNS
    item = catalog.get(slug) or abort(404)
    form, errors, result, layout = {}, {}, None, None
    widths = sorted(set(S.HOME_WIDTHS) | {item["width"]})
    if request.args:
        form = request.args
        values, errors = S.parse(item["fields"], request.args)
        width = request.args.get("fabric_width", type=int)
        if width not in widths:
            errors["fabric_width"] = "err"
        if not errors:
            result = S.fabric_layout(item["cuts"](values), width)
            layout = S.layout_svg(result)
    else:
        form = {f.key: f"{f.default:g}" for f in item["fields"]} | {"fabric_width": str(item["width"])}
    names = list(dict.fromkeys(p[0] for p in result["placements"])) if result else []
    return render_template("studio/simple.html", kind=kind, slug=slug, item=item, form=form, errors=errors,
                           widths=widths, result=result, layout=layout, names=names), (400 if errors else 200)


@bp.get("/uy-buyumlari/<slug>")
def home_item(slug):
    return _simple_project("uy", slug)


@bp.get("/oddiy-andoza/<slug>")
def simple_pattern(slug):
    return _simple_project("andoza", slug)


@bp.get("/olcham-olish")
def measure_guide():
    fields = M.FIELDS
    steps = [(i + 1, fields[key][0], text) for i, (key, text) in enumerate(guides.MEASURE_STEPS)]
    return render_template("studio/measure.html", steps=steps, tips=guides.MEASURE_TIPS)


@bp.get("/tamirlash")
def repairs():
    return render_template("studio/repairs.html", repairs=guides.REPAIRS)


@bp.get("/formulalar")
def formulas():
    docs = [(name, inspect.getdoc(mod)) for name, mod in
            (("Ko'ylak", dress), ("Yubka", skirt), ("Shim", pants), ("Matoga joylashtirish", L))]
    return render_template("studio/formulas.html", docs=docs)


STYLE_KEY = "studio_style"


@bp.route("/fason", methods=["GET", "POST"])
@limiter.limit("4 per minute;12 per day", methods=["POST"], key_func=user_or_ip)
def style_photo():
    """Kiyim rasmidan fasonni aniqlash -> eng yaqin andozani o'lcham bo'yicha ochish."""
    errors, style = {}, None
    if request.method == "POST":
        upload = request.files.get("photo")
        if request.form.get("consent") != "yes":
            errors["consent"] = "err.photo_consent"
        try:
            jpeg = style_svc.prepare_image(upload.read() if upload else b"")
        except ValidationError as exc:
            errors.update(exc.errors)
        if not errors:
            try:
                style = style_svc.analyze(jpeg)
            except style_svc.StyleError as exc:
                errors["photo"] = f"err.style_{exc.code}"
            else:
                session[STYLE_KEY] = style
        del upload  # the photo is not stored anywhere
    elif request.args.get("yangi") is None:
        style = session.get(STYLE_KEY)
    g = G.GARMENTS[style["garment"]] if style else None
    return render_template("studio/style.html", errors=errors, style=style, g=g,
                           preset=style_svc.form_values(style) if style else {}), (400 if errors else 200)


def _active_style(slug):
    style = session.get(STYLE_KEY)
    wanted = request.args.get("fason") or request.form.get("fason")
    if wanted and isinstance(style, dict) and style.get("garment") == slug:
        return style
    return None


@bp.route("/<slug>", methods=["GET", "POST"])
@limiter.limit("60 per hour", methods=["POST"])
def garment(slug):
    return _garment_page(slug)


def _garment_page(slug, saved=None):
    g = _garment(slug)
    fields = M.GARMENT_FIELDS[g["key"]]
    form = dict(M.example(g["key"]))
    form.update({"fabric_width": "150", "fold_mode": "auto", "seam": "1", "hem": "3", "flare": "4",
                 "sleeve_style": "sleeve", "silhouette": "free"})
    profile_id = request.args.get("profil", type=int)
    if profile_id and current_user.is_authenticated:
        prof = db.session.get(MeasurementProfile, profile_id)
        if prof and prof.user_id == current_user.id:
            form.update({k: v for k, v in prof.data.items() if k in M.FIELDS})
    style = _active_style(slug)
    if style and request.method == "GET":
        form.update(style_svc.form_values(style))  # the style decides length, sleeves and width
    errors, result = {}, None
    if request.method == "POST" or saved is not None:
        form = dict(saved.form) if saved is not None else request.form.to_dict()
        try:
            m = M.parse(g["key"], form)
        except M.MeasurementError as exc:
            errors = exc.errors
        else:
            opts = _options(form, g["key"])
            built = _build(g, m, opts)
            pieces = built["pieces"]
            try:
                lay = wardrobe.best_layout(pieces, opts)
                layout_error = None
            except L.LayoutError as exc:
                lay, layout_error = None, str(exc)
            result = {
                "m": m, "opts": opts, "checks": built["checks"],
                "warnings": [g["warnings"][w] for w in built["warnings"] if w in g["warnings"]],
                "pieces": [(p, render.piece_svg(p, seam=opts["seam"], hem=opts["hem"], color=render.PIECE_COLORS[i % 5]))
                           for i, p in enumerate(pieces)],
                "layout": lay, "layout_svg": render.layout_svg(lay) if lay else None, "layout_error": layout_error,
                "widths": L.best_for_widths(pieces, M.FABRIC_WIDTHS, seam=opts["seam"], hem=opts["hem"],
                                            directional=opts["directional"]),
            }
    sleeveless = g["key"] == "dress" and form.get("sleeve_style") == "none"
    fitted = g["key"] == "dress" and form.get("silhouette") == "fitted"
    steps = G.dress_steps(g, sleeveless=sleeveless, fitted=fitted) if g["key"] == "dress" else g["steps"]
    tools = (g["tools"] + (g.get("tools_sleeveless", []) if sleeveless else [])
             + (g.get("tools_fitted", []) if fitted else []))
    return render_template(
        "studio/garment.html", g=g, slug=slug, fields=[(k, M.FIELDS[k]) for k in fields], form=form,
        errors=errors, result=result, widths=M.FABRIC_WIDTHS, labels=G.CHECK_LABELS, profiles=_profiles(),
        steps=steps, tools=tools, style=style, saved=saved,
    ), (400 if errors else 200)


@bp.post("/<slug>/andoza.pdf")
@limiter.limit("20 per hour")
def pattern_pdf(slug):
    g = _garment(slug)
    try:
        m = M.parse(g["key"], request.form)
    except M.MeasurementError:
        abort(400)
    opts = _options(request.form, g["key"])
    built = _build(g, m, opts)
    text = {k: t(f"studio.pdf_{k}") for k in render.PDF_TEXT_UZ}
    pdf = render.pattern_pdf(built["pieces"], seam=opts["seam"], hem=opts["hem"],
                             title=t("studio.pdf_title", name=st(g["name"])), fonts_dir=FONTS, text=text, name=st)
    return Response(pdf, mimetype="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="women-uz-{slug}-andoza.pdf"'})


@bp.post("/olchamlar")
@login_required
def save_profile():
    label = " ".join(str(request.form.get("label", "")).split())[:60] or "O'lchamlarim"
    data = {}
    for k in M.FIELDS:
        raw = str(request.form.get(k, "")).strip().replace(",", ".")
        if not raw:
            continue
        try:
            v = float(raw)
        except ValueError:
            continue
        lo, hi = M.FIELDS[k][2], M.FIELDS[k][3]
        if lo <= v <= hi:
            data[k] = round(v, 1)
    if not data:
        flash(t("studio.nothing_to_save"), "error")
    elif len(_profiles()) >= 10:
        flash(t("studio.too_many_profiles"), "error")
    else:
        db.session.add(MeasurementProfile(user_id=current_user.id, label=label, data=data))
        db.session.commit()
        flash(t("studio.saved"), "success")
    back = request.form.get("back", "")
    return redirect(back if back.startswith("/studiya/") else url_for("studio.index"))


@bp.post("/olchamlar/<int:pid>/ochirish")
@login_required
def delete_profile(pid):
    prof = db.session.get(MeasurementProfile, pid)
    if prof is None or prof.user_id != current_user.id:
        abort(404)
    db.session.delete(prof)
    db.session.commit()
    flash(t("flash.deleted"), "success")
    back = request.form.get("back", "")
    return redirect(back if back.startswith("/studiya/") else url_for("studio.index"))


# ---------------------------------------------------------------------------
# Mening kiyimlarim (saved garments) and the public catalog
# ---------------------------------------------------------------------------

def _mine_or_404(item_id):
    item = wardrobe.owned(item_id, current_user)
    if item is None:
        abort(404)
    return item


@bp.post("/<slug>/saqlash")
@login_required
@limiter.limit("30 per hour", key_func=user_or_ip)
def save_garment(slug):
    _garment(slug)
    try:
        item = wardrobe.save(current_user, slug, request.form, request.form.get("title"))
    except ValidationError as exc:
        flash(t(next(iter(exc.errors.values()))), "error")
        return redirect(url_for("studio.garment", slug=slug))
    flash(t("wardrobe.saved"), "success")
    return redirect(url_for("studio.my_garments", _anchor=f"ish-{item.id}"))


@bp.get("/mening-kiyimlarim")
@login_required
def my_garments():
    items = wardrobe.mine(current_user)
    thumbs = {}
    for it in items:
        pcs, opts = wardrobe.pieces(it)
        if pcs:
            thumbs[it.id] = render.piece_svg(pcs[0], seam=opts["seam"], hem=opts["hem"], color=render.PIECE_COLORS[0])
    return render_template("studio/mine.html", items=items, thumbs=thumbs, garments=G.GARMENTS,
                           limit=wardrobe.MAX_PER_USER, errors={})


@bp.get("/kiyim/<int:item_id>")
@login_required
def open_garment(item_id):
    item = _mine_or_404(item_id)
    return _garment_page(item.slug, saved=item)


@bp.post("/kiyim/<int:item_id>/nom")
@login_required
def rename_garment(item_id):
    item = _mine_or_404(item_id)
    try:
        wardrobe.rename(item, request.form.get("title"))
        flash(t("wardrobe.renamed"), "success")
    except ValidationError:
        flash(t("err.wardrobe_title"), "error")
    return redirect(url_for("studio.my_garments", _anchor=f"ish-{item.id}"))


@bp.post("/kiyim/<int:item_id>/ochirish")
@login_required
def delete_garment(item_id):
    wardrobe.delete(_mine_or_404(item_id))
    flash(t("flash.deleted"), "success")
    return redirect(url_for("studio.my_garments"))


@bp.post("/kiyim/<int:item_id>/andoza.pdf")
@login_required
@limiter.limit("20 per hour", key_func=user_or_ip)
def garment_pdf(item_id):
    item = _mine_or_404(item_id)
    pcs, opts = wardrobe.pieces(item)
    if not pcs:
        abort(400)
    text = {k: t(f"studio.pdf_{k}") for k in render.PDF_TEXT_UZ}
    pdf = render.pattern_pdf(pcs, seam=opts["seam"], hem=opts["hem"],
                             title=t("studio.pdf_title", name=st(G.GARMENTS[item.slug]["name"])), fonts_dir=FONTS,
                             text=text, name=st)
    return Response(pdf, mimetype="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="women-uz-{item.slug}-{item.id}-andoza.pdf"'})


@bp.post("/kiyim/<int:item_id>/katalog")
@login_required
@limiter.limit("20 per day", key_func=user_or_ip)
def publish_garment(item_id):
    item = _mine_or_404(item_id)
    try:
        wardrobe.submit_public(item, request.files.get("photo"), request.form.get("note"), request.form.get("consent"))
    except ValidationError as exc:
        for key in exc.errors.values():
            flash(t(key), "error")
        return redirect(url_for("studio.my_garments", _anchor=f"ish-{item.id}"))
    flash(t("wardrobe.sent_review"), "success")
    return redirect(url_for("studio.my_garments", _anchor=f"ish-{item.id}"))


@bp.post("/kiyim/<int:item_id>/katalogdan")
@login_required
def withdraw_garment(item_id):
    wardrobe.withdraw(_mine_or_404(item_id))
    flash(t("wardrobe.withdrawn"), "success")
    return redirect(url_for("studio.my_garments"))


@bp.get("/katalog")
def catalog():
    slug = request.args.get("turi")
    slug = slug if slug in G.GARMENTS else None
    items = wardrobe.public_items(slug)
    return render_template("studio/catalog.html", items=items, garments=G.GARMENTS, slug=slug,
                           sellers=wardrobe.market_links({it.user_id for it in items}))


@bp.get("/katalog/rasm/<int:item_id>.webp")
def catalog_photo(item_id):
    from ..models import SavedGarment
    item = db.session.get(SavedGarment, item_id)
    if not wardrobe.photo_visible(item, current_user):
        abort(404)
    resp = Response(item.photo_webp, mimetype="image/webp")
    resp.headers["Cache-Control"] = "public, max-age=86400" if item.status == "public" else "no-store"
    return resp


@bp.get("/katalog/tekshiruv")
@login_required
def catalog_review():
    if not current_user.has_role("admin"):
        abort(403)
    return render_template("studio/catalog_review.html", items=wardrobe.pending_items(), garments=G.GARMENTS)


@bp.post("/katalog/<int:item_id>/qaror")
@login_required
def catalog_decide(item_id):
    if not current_user.has_role("admin"):
        abort(403)
    from ..models import SavedGarment
    item = db.session.get(SavedGarment, item_id) or abort(404)
    wardrobe.moderate(item, request.form.get("decision") == "approve")
    flash(t("wardrobe.decided"), "success")
    return redirect(url_for("studio.catalog_review"))
