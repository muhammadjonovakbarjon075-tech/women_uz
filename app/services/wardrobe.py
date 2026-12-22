"""Tikuv studiyasi: "Mening kiyimlarim" (saved garments) and the public catalog of finished pieces.

Measurements are personal: they stay in the owner's saved form and are never shown in the catalog.
The catalog shows only the photo, garment type, fabric width, approximate fabric length and a short note,
and every entry is checked by an admin first.
"""
from datetime import datetime, timezone

from sqlalchemy import func, select

from ..extensions import db
from ..models import SavedGarment, User
from ..studio import garments as G
from ..studio.formulas import layout as L
from ..studio.formulas import measurements as M
from . import ValidationError, clean_text

MAX_PER_USER = 50
OPTION_KEYS = ("fabric_width", "fabric_width_custom", "fold_mode", "seam", "hem", "flare", "sleeve_style",
               "silhouette", "directional")


def options(form, garment_key):
    """Cutting options with safe defaults (the same rules as the studio form)."""
    def num(name, default, lo, hi):
        try:
            v = float(str(form.get(name, default)).replace(",", "."))
            return v if lo <= v <= hi else default
        except ValueError:
            return default
    width_raw = form.get("fabric_width", "150")
    width = num("fabric_width_custom", 150, 60, 320) if width_raw == "custom" else num("fabric_width", 150, 60, 320)
    return {
        "fabric_width": width,
        "fold_mode": form.get("fold_mode") if form.get("fold_mode") in ("auto", "folded", "single") else "auto",
        "seam": num("seam", 1.0, 0.5, 2.0),
        "hem": num("hem", 3.0, 1.0, 6.0),
        "flare": num("flare", 4.0, 0.0, 15.0) if garment_key == "dress" else 0.0,
        "sleeveless": garment_key == "dress" and form.get("sleeve_style") == "none",
        "fitted": garment_key == "dress" and form.get("silhouette") == "fitted",
        "directional": form.get("directional") == "1",
    }


def build(g, m, opts):
    if g["key"] == "dress":
        return g["module"].build(m, flare=opts["flare"], sleeveless=opts["sleeveless"], fitted=opts["fitted"])
    return g["module"].build(m)


def best_layout(pieces, opts):
    """Shortest layout for the chosen fold mode. Raises LayoutError if nothing fits."""
    def run(folded):
        return L.layout(pieces, fabric_width=opts["fabric_width"], folded=folded, seam=opts["seam"],
                        hem=opts["hem"], directional=opts["directional"])
    if opts["fold_mode"] != "auto":
        return run(opts["fold_mode"] == "folded")
    candidates = []
    for folded in (True, False):
        try:
            candidates.append(run(folded))
        except L.LayoutError:
            pass
    if not candidates:
        raise L.LayoutError("all")
    return min(candidates, key=lambda r: (r["length_cm"], not r["folded"]))


def _clean_form(slug, form) -> dict:
    g = G.GARMENTS[slug]
    keep = list(M.GARMENT_FIELDS[g["key"]]) + list(OPTION_KEYS)
    return {k: str(form.get(k, ""))[:20] for k in keep if form.get(k) not in (None, "")}


def count_for(user) -> int:
    return db.session.scalar(select(func.count(SavedGarment.id)).where(SavedGarment.user_id == user.id)) or 0


def save(user, slug, form, title=None) -> SavedGarment:
    g = G.GARMENTS.get(slug)
    if g is None:
        raise ValidationError({"slug": "err.wardrobe_slug"})
    if count_for(user) >= MAX_PER_USER:
        raise ValidationError({"title": "err.wardrobe_limit"})
    try:
        m = M.parse(g["key"], form)
    except M.MeasurementError:
        raise ValidationError({"form": "err.wardrobe_form"}) from None
    opts = options(form, g["key"])
    try:
        length = best_layout(build(g, m, opts)["pieces"], opts)["length_cm"]
    except L.LayoutError:
        length = None
    title = clean_text(title, max_len=60) or g["name"]
    item = SavedGarment(user_id=user.id, slug=slug, title=title, form=_clean_form(slug, form),
                        fabric_width=int(opts["fabric_width"]), fabric_cm=int(round(length)) if length else None)
    db.session.add(item)
    db.session.commit()
    return item


def owned(item_id, user) -> SavedGarment | None:
    item = db.session.get(SavedGarment, item_id)
    return item if item is not None and user.is_authenticated and item.user_id == user.id else None


def mine(user):
    return db.session.scalars(select(SavedGarment).where(SavedGarment.user_id == user.id)
                              .order_by(SavedGarment.created_at.desc(), SavedGarment.id.desc())).all()


def rename(item, title):
    title = clean_text(title, max_len=60)
    if len(title) < 2:
        raise ValidationError({"title": "err.wardrobe_title"})
    item.title = title
    db.session.commit()


def delete(item):
    db.session.delete(item)
    db.session.commit()


def pieces(item):
    """Rebuild the pattern pieces from the saved form (None if the form no longer validates)."""
    g = G.GARMENTS.get(item.slug)
    if g is None:
        return None, None
    try:
        m = M.parse(g["key"], item.form)
    except M.MeasurementError:
        return None, None
    opts = options(item.form, g["key"])
    return build(g, m, opts)["pieces"], opts


def submit_public(item, upload, note, consent):
    """Offer a saved garment to the public catalog with a photo of the finished piece."""
    from .market import _photo_bytes

    errors = {}
    if consent != "yes":
        errors["consent"] = "err.wardrobe_consent"
    note = clean_text(note, max_len=200)
    try:
        photo = _photo_bytes(upload)
    except ValidationError as exc:
        photo, errors["photo"] = None, exc.errors.get("photos", "err.market_photo_format")
    if photo is None and "photo" not in errors and item.photo_webp is None:
        errors["photo"] = "err.wardrobe_photo"
    if errors:
        raise ValidationError(errors)
    if photo is not None:
        item.photo_webp = photo
    item.note = note
    item.status = "pending"
    item.published_at = None
    db.session.commit()


def withdraw(item):
    item.status, item.published_at = "private", None
    item.photo_webp = None
    db.session.commit()


def moderate(item, approve: bool):
    if item.status != "pending":
        return
    item.status = "public" if approve else "rejected"
    item.published_at = datetime.now(timezone.utc).replace(tzinfo=None) if approve else None
    db.session.commit()


def public_items(slug=None):
    stmt = (select(SavedGarment).join(User, User.id == SavedGarment.user_id)
            .where(SavedGarment.status == "public", User.is_active_flag.is_(True)))
    if slug in G.GARMENTS:
        stmt = stmt.where(SavedGarment.slug == slug)
    return db.session.scalars(stmt.order_by(SavedGarment.published_at.desc(), SavedGarment.id.desc()).limit(120)).all()


def pending_items():
    return db.session.scalars(select(SavedGarment).where(SavedGarment.status == "pending")
                              .order_by(SavedGarment.updated_at)).all()


def photo_visible(item, user) -> bool:
    if item is None or item.photo_webp is None:
        return False
    if item.status == "public" and item.user.is_active_flag:
        return True
    return user.is_authenticated and (item.user_id == user.id or user.has_role("admin"))


def market_links(user_ids) -> dict[int, int]:
    """Author -> their newest active clothing listing in Hunarmand bozori (only if one exists)."""
    from ..models import Product

    if not user_ids:
        return {}
    rows = db.session.execute(select(Product.seller_id, func.max(Product.id))
                              .where(Product.seller_id.in_(user_ids), Product.status == "active",
                                     Product.category == "kiyim")
                              .group_by(Product.seller_id)).all()
    return {uid: pid for uid, pid in rows}
