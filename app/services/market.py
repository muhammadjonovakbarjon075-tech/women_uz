"""Hunarmand bozori: women list handmade goods; buyers contact the seller directly.

Deliberately no online payment or "guaranteed delivery": that needs a payment provider and a
legal entity. The platform says so openly and warns against paying in full in advance.
"""
from __future__ import annotations

import re
from io import BytesIO

from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import (DELIVERY_OPTIONS, PRODUCT_CATEGORIES, REPORT_REASONS, Product, ProductPhoto,
                      ProductReport, User)
from . import ValidationError, clean_text
from .auth import REGIONS
from .places import districts_of

MIN_PRICE, MAX_PRICE = 1_000, 100_000_000
MAX_PHOTOS = 3
PHOTO_MAX_BYTES = 8 * 1024 * 1024
PHOTO_MAX_PIXELS = 40_000_000
PHOTO_SIDE = 1000
PER_PAGE = 24
SORTS = ("yangi", "arzon", "qimmat")
HIDE_AFTER_REPORTS = 3  # distinct reports hide a listing until an admin looks at it
_TG = re.compile(r"^[A-Za-z][A-Za-z0-9_]{4,31}$")


# ---------------------------------------------------------------- photos

def _photo_bytes(upload) -> bytes | None:
    """Validate one upload and re-encode it as WebP (drops EXIF/GPS). None for an empty file field."""
    from PIL import Image, ImageOps, UnidentifiedImageError

    if upload is None or not getattr(upload, "filename", ""):
        return None
    data = upload.read(PHOTO_MAX_BYTES + 1)
    if not data:
        return None
    if len(data) > PHOTO_MAX_BYTES:
        raise ValidationError({"photos": "err.market_photo_big"})
    try:
        Image.MAX_IMAGE_PIXELS = PHOTO_MAX_PIXELS
        probe = Image.open(BytesIO(data))
        fmt = probe.format
        probe.verify()
        if fmt not in ("JPEG", "PNG", "WEBP"):
            raise UnidentifiedImageError(fmt)
        img = ImageOps.exif_transpose(Image.open(BytesIO(data))).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError):
        raise ValidationError({"photos": "err.market_photo_format"}) from None
    if min(img.size) < 200:
        raise ValidationError({"photos": "err.market_photo_small"})
    img.thumbnail((PHOTO_SIDE, PHOTO_SIDE), Image.LANCZOS)
    out = BytesIO()
    img.save(out, "WEBP", quality=78, method=6)
    return out.getvalue()


def _read_photos(uploads) -> list[bytes]:
    files = [u for u in (uploads or []) if u is not None and getattr(u, "filename", "")]
    if len(files) > MAX_PHOTOS:
        raise ValidationError({"photos": "err.market_photo_count"})
    return [b for b in (_photo_bytes(u) for u in files) if b]


# ---------------------------------------------------------------- validation

def _telegram(value) -> str | None:
    raw = (value or "").strip()
    raw = re.sub(r"^(https?://)?(www\.)?(t\.me|telegram\.me)/", "", raw).lstrip("@").strip("/")
    if not raw:
        return None
    if not _TG.match(raw):
        raise ValidationError({"telegram": "err.market_telegram"})
    return raw


def _validate(form) -> dict:
    errors: dict[str, str] = {}
    data = {
        "title": clean_text(form.get("title"), max_len=100),
        "description": (form.get("description") or "").strip(),
        "category": form.get("category"),
        "region": form.get("region"),
        "district": clean_text(form.get("district"), max_len=80) or None,
        "delivery": form.get("delivery") or "kelishiladi",
        "show_phone": form.get("show_phone") == "1",
    }
    if not (3 <= len(data["title"]) <= 100):
        errors["title"] = "err.market_title"
    if not (10 <= len(data["description"]) <= 2000):
        errors["description"] = "err.market_description"
    if data["category"] not in PRODUCT_CATEGORIES:
        errors["category"] = "err.category"
    if data["region"] not in REGIONS:
        errors["region"] = "err.region"
    elif data["district"] and data["district"] not in districts_of(data["region"]):
        errors["district"] = "err.market_district"
    if data["delivery"] not in DELIVERY_OPTIONS:
        errors["delivery"] = "err.market_delivery"
    try:
        price = int(str(form.get("price", "")).replace(" ", "").replace(",", ""))
        if not (MIN_PRICE <= price <= MAX_PRICE):
            raise ValueError
        data["price"] = price
    except ValueError:
        errors["price"] = "err.market_price"
    try:
        data["telegram"] = _telegram(form.get("telegram"))
    except ValidationError as exc:
        errors.update(exc.errors)
        data["telegram"] = None
    if not errors and not data["telegram"] and not data["show_phone"]:
        errors["telegram"] = "err.market_contact"
    if errors:
        raise ValidationError(errors)
    return data


# ---------------------------------------------------------------- create / edit / status

def create_product(seller: User, form, uploads) -> Product:
    errors = {}
    try:
        data = _validate(form)
    except ValidationError as exc:
        errors.update(exc.errors)
        data = None
    try:
        photos = _read_photos(uploads)
        if not photos:
            errors.setdefault("photos", "err.market_photo_missing")
    except ValidationError as exc:
        errors.update(exc.errors)
    if errors:
        raise ValidationError(errors)
    product = Product(seller=seller, **data)
    product.photos = [ProductPhoto(position=i, webp=b) for i, b in enumerate(photos)]
    db.session.add(product)
    db.session.commit()
    return product


def update_product(product: Product, form, uploads) -> Product:
    """Fields are replaced; new photos (if any were chosen) replace the old ones."""
    errors = {}
    try:
        data = _validate(form)
    except ValidationError as exc:
        errors.update(exc.errors)
        data = None
    try:
        photos = _read_photos(uploads)
    except ValidationError as exc:
        errors.update(exc.errors)
    if errors:
        raise ValidationError(errors)
    for k, v in data.items():
        setattr(product, k, v)
    if photos:
        product.photos = [ProductPhoto(position=i, webp=b) for i, b in enumerate(photos)]
    db.session.commit()
    return product


def can_manage(product: Product, user) -> bool:
    return bool(user and user.is_authenticated and product.seller_id == user.id)


def set_sold(product: Product, user, sold: bool) -> None:
    if not can_manage(product, user):
        raise PermissionError
    if product.status == "hidden":
        raise PermissionError
    product.status = "sold" if sold else "active"
    db.session.commit()


def delete_product(product: Product, user) -> None:
    if not can_manage(product, user):
        raise PermissionError
    db.session.delete(product)
    db.session.commit()


def set_hidden(product: Product, admin, hidden: bool) -> None:
    if not admin.has_role("admin"):
        raise PermissionError
    product.status = "hidden" if hidden else "active"
    if not hidden:  # reviewed: clear the reports that hid it
        for r in list(product.reports):
            db.session.delete(r)
    db.session.commit()


# ---------------------------------------------------------------- reports

def report_product(product: Product, user: User, reason, note) -> ProductReport:
    if product.seller_id == user.id:
        raise ValidationError({"reason": "err.market_own_report"})
    if reason not in REPORT_REASONS:
        raise ValidationError({"reason": "err.market_reason"})
    note = clean_text(note, max_len=300) or None
    if note and len(note) > 300:
        raise ValidationError({"note": "err.market_note"})
    report = ProductReport(product=product, user=user, reason=reason, note=note)
    db.session.add(report)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ValidationError({"reason": "err.market_already_reported"}) from None
    count = db.session.scalar(select(func.count(ProductReport.id)).where(ProductReport.product_id == product.id))
    if count >= HIDE_AFTER_REPORTS and product.status == "active":
        product.status = "hidden"
        db.session.commit()
    return report


def reported_products():
    counts = (select(ProductReport.product_id, func.count(ProductReport.id).label("n"))
              .group_by(ProductReport.product_id).subquery())
    rows = db.session.execute(
        select(Product, counts.c.n).join(counts, counts.c.product_id == Product.id)
        .order_by(counts.c.n.desc(), Product.created_at.desc())).all()
    return rows


# ---------------------------------------------------------------- listing

def _public():
    """Active listings of sellers who are not blocked."""
    return select(Product).join(Product.seller).where(Product.status == "active", User.is_active_flag.is_(True))


def search(*, category=None, region=None, q=None, price_from=None, price_to=None, sort="yangi", page=1):
    stmt = _public()
    if category in PRODUCT_CATEGORIES:
        stmt = stmt.where(Product.category == category)
    if region in REGIONS:
        stmt = stmt.where(Product.region == region)
    q = clean_text(q, max_len=60)[:60]
    if q:
        like = f"%{q.lower()}%"
        stmt = stmt.where(or_(func.lower(Product.title).like(like), func.lower(Product.description).like(like)))
    for value, op in ((price_from, "ge"), (price_to, "le")):
        try:
            v = int(str(value).replace(" ", "")) if value not in (None, "") else None
        except ValueError:
            v = None
        if v is not None:
            stmt = stmt.where(Product.price >= v if op == "ge" else Product.price <= v)
    total = db.session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    order = {"arzon": Product.price.asc(), "qimmat": Product.price.desc()}.get(sort, Product.created_at.desc())
    page = max(1, page)
    items = db.session.scalars(stmt.options(selectinload(Product.photos)).order_by(order, Product.id.desc()).offset((page - 1) * PER_PAGE).limit(PER_PAGE)).all()
    return items, total


def by_seller(user: User):
    return db.session.scalars(select(Product).where(Product.seller_id == user.id).order_by(Product.created_at.desc())).all()


def active_count() -> int:
    return db.session.scalar(select(func.count()).select_from(_public().subquery())) or 0


def visible_to(product: Product, user) -> bool:
    if product.status != "hidden" and product.seller.is_active_flag:
        return True
    return can_manage(product, user) or bool(user and user.is_authenticated and user.has_role("admin"))


# Academy craft -> the market category its graduates usually sell in.
CRAFT_CATEGORY = {
    "tikuvchilik": "kiyim", "handmade": "taqinchoq", "pazandalik": "shirinlik", "chocoberry": "shirinlik",
    "toquvchilik": "toquv", "epoksid-smola": "uy_bezak", "gips": "uy_bezak", "xattotlik": "uy_bezak",
}


def prefill(args) -> dict:
    """Values carried over from the calculator (?narx=) or a craft page (?turi=)."""
    out = {}
    try:
        price = int(str(args.get("narx", "")).replace(" ", ""))
        if MIN_PRICE <= price <= MAX_PRICE:
            out["price"] = str(price)
    except ValueError:
        pass
    if args.get("turi") in PRODUCT_CATEGORIES:
        out["category"] = args.get("turi")
    return out


def related(product: Product, limit: int = 4):
    """The seller's other listings and similar ones from other sellers (same category, region first)."""
    base = _public().options(selectinload(Product.photos)).where(Product.id != product.id)
    same_seller = db.session.scalars(base.where(Product.seller_id == product.seller_id)
                                     .order_by(Product.created_at.desc()).limit(limit)).all()
    similar = db.session.scalars(base.where(Product.seller_id != product.seller_id, Product.category == product.category)
                                 .order_by((Product.region == product.region).desc(), Product.created_at.desc())
                                 .limit(limit)).all()
    return same_seller, similar


MIN_FOR_RANGE = 3


def price_range(category):
    """Price range of active listings of one kind, shown next to a calculated price.
    Returns None unless there are enough listings to say anything honest."""
    if category not in PRODUCT_CATEGORIES:
        return None
    prices = sorted(db.session.scalars(_public().with_only_columns(Product.price)
                                       .where(Product.category == category, Product.status == "active")).all())
    if len(prices) < MIN_FOR_RANGE:
        return None
    mid = prices[len(prices) // 2] if len(prices) % 2 else (prices[len(prices) // 2 - 1] + prices[len(prices) // 2]) // 2
    return {"min": prices[0], "median": mid, "max": prices[-1], "n": len(prices)}
