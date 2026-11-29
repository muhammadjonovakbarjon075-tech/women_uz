"""Mahalla: residents choose their MFY, write to the women's activist (faol), read her announcements.

Privacy:
* The faol's name and Telegram link appear on the MFY page only if SHE switches it on.
* Her phone number is never shown.
* A resident's phone is attached to her message only if she ticks the consent box.
* Messages are visible only to the faol of that MFY (not to other admins).
No MFYs or people are pre-filled: the admin adds MFYs (one by one or from a CSV file).
"""
import csv
import io
from datetime import date

from sqlalchemy import func, select

from ..extensions import db
from ..models import Mahalla, MahallaMessage, MahallaPost, User
from . import ValidationError, clean_text
from .auth import REGIONS, normalize_phone
from .places import canonical_district, districts_of

TOPICS = ("ish", "kurs", "ijtimoiy", "tadbirkorlik", "oila", "boshqa")
MAX_CSV_ROWS = 5000


# ---------------------------------------------------------------- browsing

def districts(region: str) -> list[str]:
    """All districts and cities of the region from the built-in list (not only those with mahallas)."""
    return list(districts_of(region)) if region in REGIONS else []


def find(region=None, district=None, q=None, limit=200):
    stmt = select(Mahalla).order_by(Mahalla.name)
    if region in REGIONS:
        stmt = stmt.where(Mahalla.region == region)
    if district:
        stmt = stmt.where(Mahalla.district == district)
    q = clean_text(q, max_len=60)
    if q:
        stmt = stmt.where(func.lower(Mahalla.name).contains(q.lower()))
    return db.session.scalars(stmt.limit(limit)).all()


def faol_of(mahalla: Mahalla) -> User | None:
    return db.session.scalar(select(User).where(User.role == "mfy_admin", User.mahalla_id == mahalla.id))


def visible_posts(mahalla: Mahalla, today: date | None = None):
    today = today or date.today()
    return [p for p in mahalla.posts if p.deadline is None or p.deadline >= today]


def set_home(user: User, mahalla: Mahalla) -> None:
    if user.role == "mfy_admin" and user.mahalla_id and user.mahalla_id != mahalla.id:
        raise ValidationError({"mahalla": "err.faol_fixed"})
    user.mahalla_id = mahalla.id
    db.session.commit()


# ---------------------------------------------------------------- messages

def send_message(user: User, mahalla: Mahalla, *, topic, text, share_phone) -> MahallaMessage:
    text = (text or "").strip()
    errors = {}
    if topic not in TOPICS:
        errors["topic"] = "err.category"
    if not (10 <= len(text) <= 2000):
        errors["text"] = "err.app_message"
    if faol_of(mahalla) is None:
        errors["text"] = "err.no_faol"
    if errors:
        raise ValidationError(errors)
    msg = MahallaMessage(mahalla_id=mahalla.id, sender_id=user.id, topic=topic, text=text, share_phone=bool(share_phone))
    db.session.add(msg)
    db.session.commit()
    return msg


def inbox(faol: User):
    return db.session.scalars(
        select(MahallaMessage).where(MahallaMessage.mahalla_id == faol.mahalla_id)
        .order_by(MahallaMessage.created_at.desc()).limit(200)
    ).all()


def unread_count(faol: User) -> int:
    if faol.role != "mfy_admin" or not faol.mahalla_id:
        return 0
    return db.session.scalar(select(func.count(MahallaMessage.id)).where(
        MahallaMessage.mahalla_id == faol.mahalla_id, MahallaMessage.is_read.is_(False))) or 0


# ---------------------------------------------------------------- faol panel

def create_post(faol: User, *, title, body, deadline) -> MahallaPost:
    title = clean_text(title, max_len=160)
    body = (body or "").strip()
    errors = {}
    if not (5 <= len(title) <= 160):
        errors["title"] = "err.title"
    if not (10 <= len(body) <= 3000):
        errors["body"] = "err.description"
    deadline_value = None
    if deadline:
        try:
            deadline_value = date.fromisoformat(deadline)
            if deadline_value < date.today():
                errors["deadline"] = "err.deadline_past"
        except ValueError:
            errors["deadline"] = "err.deadline"
    if errors:
        raise ValidationError(errors)
    post = MahallaPost(mahalla_id=faol.mahalla_id, author_id=faol.id, title=title, body=body, deadline=deadline_value)
    db.session.add(post)
    db.session.commit()
    return post


def update_faol_profile(faol: User, *, public, telegram_url, show_telegram) -> None:
    url = (telegram_url or "").strip()
    if url and not (url.startswith("https://t.me/") and 14 <= len(url) <= 120 and " " not in url):
        raise ValidationError({"telegram_url": "err.telegram_url"})
    faol.faol_public = bool(public)
    faol.telegram_url = url or None
    faol.show_telegram = bool(show_telegram) and bool(url)
    db.session.commit()


# ---------------------------------------------------------------- admin

def _validate_place(name, region, district) -> tuple[str, str, str, dict]:
    name = clean_text(name, max_len=120)
    errors = {}
    if not (2 <= len(name) <= 120):
        errors["name"] = "err.mahalla_name"
    if region not in REGIONS:
        errors["region"] = "err.region"
    district = canonical_district(region, clean_text(district, max_len=80)) if region in REGIONS else None
    if region in REGIONS and district is None:
        errors["district"] = "err.district"
    return name, region, district, errors


def _validate_contact(phone, address) -> tuple[str | None, str | None, dict]:
    """Optional office phone (any Uzbek number, mobile or landline) and address."""
    errors = {}
    raw_phone = clean_text(phone, max_len=30)
    norm = normalize_phone(raw_phone) if raw_phone else None
    if raw_phone and norm is None:
        errors["phone"] = "err.mfy_phone"
    address = clean_text(address, max_len=200) or None
    if address and len(address) < 5:
        errors["address"] = "err.mfy_address"
    return norm, address, errors


def update_contact(mahalla: Mahalla, *, phone, address) -> None:
    norm, address, errors = _validate_contact(phone, address)
    if errors:
        raise ValidationError(errors)
    mahalla.phone, mahalla.address = norm, address
    db.session.commit()


def add_mahalla(*, name, region, district, phone=None, address=None) -> Mahalla:
    name, region, district, errors = _validate_place(name, region, district)
    norm_phone, address, contact_errors = _validate_contact(phone, address)
    errors.update(contact_errors)
    if not errors and db.session.scalar(select(Mahalla.id).where(
            Mahalla.name == name, Mahalla.region == region, Mahalla.district == district)):
        errors["name"] = "err.mahalla_exists"
    if errors:
        raise ValidationError(errors)
    m = Mahalla(name=name, region=region, district=district, phone=norm_phone, address=address)
    db.session.add(m)
    db.session.commit()
    return m


def import_csv(raw: bytes) -> dict[str, int]:
    """CSV columns: name, region, district (header row required), optional phone and address.
    Region must match the site's list exactly; a row with a bad phone or address counts as invalid."""
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValidationError({"file": "err.csv_encoding"}) from None
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or not {"name", "region", "district"} <= {f.strip() for f in reader.fieldnames}:
        raise ValidationError({"file": "err.csv_header"})
    stats = {"added": 0, "skipped": 0, "invalid": 0}
    existing = {(m.name, m.region, m.district) for m in db.session.scalars(select(Mahalla))}
    for i, row in enumerate(reader):
        if i >= MAX_CSV_ROWS:
            break
        row = {k.strip(): (v or "") for k, v in row.items() if k}
        if not row.get("name", "").strip():
            continue  # unfilled line of the template
        name, region, district, errors = _validate_place(row.get("name"), row.get("region", "").strip(), row.get("district"))
        norm_phone, address, contact_errors = _validate_contact(row.get("phone"), row.get("address"))
        if errors or contact_errors:
            stats["invalid"] += 1
            continue
        if (name, region, district) in existing:
            stats["skipped"] += 1
            continue
        db.session.add(Mahalla(name=name, region=region, district=district, phone=norm_phone, address=address))
        existing.add((name, region, district))
        stats["added"] += 1
    db.session.commit()
    return stats


def assign_faol(mahalla: Mahalla, phone: str) -> User:
    norm = normalize_phone(phone)
    user = db.session.scalar(select(User).where(User.phone == norm)) if norm else None
    if user is None:
        raise ValidationError({"phone": "err.user_not_found"})
    if user.role == "admin":
        raise ValidationError({"phone": "err.role"})
    current = faol_of(mahalla)
    if current and current.id != user.id:
        current.role = "user"  # one faol per MFY; the previous one becomes a regular user
    user.role = "mfy_admin"
    user.mahalla_id = mahalla.id
    db.session.commit()
    return user


def remove_faol(mahalla: Mahalla) -> None:
    current = faol_of(mahalla)
    if current:
        current.role = "user"
        current.faol_public = False
        db.session.commit()
