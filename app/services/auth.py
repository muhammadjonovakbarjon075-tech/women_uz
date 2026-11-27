"""Registration / login logic."""
import re

from sqlalchemy import select

from ..extensions import db
from ..models import ROLES, User
from . import ValidationError, clean_text

REGIONS = (
    "Toshkent shahri", "Toshkent viloyati", "Andijon", "Buxoro", "Farg'ona", "Jizzax",
    "Xorazm", "Namangan", "Navoiy", "Qashqadaryo", "Qoraqalpog'iston", "Samarqand",
    "Sirdaryo", "Surxondaryo",
)

_DIGITS = re.compile(r"\D+")


def normalize_phone(raw: str) -> str | None:
    """Return +998XXXXXXXXX or None. Accepts '90 123 45 67', '+998 90 123-45-67', '998901234567'."""
    digits = _DIGITS.sub("", raw or "")
    if len(digits) == 9:
        digits = "998" + digits
    if len(digits) == 12 and digits.startswith("998"):
        return "+" + digits
    return None


def register_user(*, name, phone, password, password2, region, consent) -> User:
    errors: dict[str, str] = {}
    name = clean_text(name, max_len=80)
    norm_phone = normalize_phone(phone)

    if not (2 <= len(name) <= 80):
        errors["name"] = "err.name"
    if not norm_phone:
        errors["phone"] = "err.phone"
    elif db.session.scalar(select(User).where(User.phone == norm_phone)):
        errors["phone"] = "err.phone_taken"
    if not password or len(password) < 8 or len(password) > 128:
        errors["password"] = "err.password_len"
    elif password != password2:
        errors["password2"] = "err.password_match"
    if region and region not in REGIONS:
        errors["region"] = "err.region"
    if not consent:
        errors["consent"] = "err.consent"
    if errors:
        raise ValidationError(errors)

    user = User(name=name, phone=norm_phone, region=region or None, role="user")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


def authenticate(phone, password) -> User | None:
    norm = normalize_phone(phone)
    if not norm or not password:
        return None
    user = db.session.scalar(select(User).where(User.phone == norm))
    if user and user.is_active and user.check_password(password):
        return user
    return None


TEMP_ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"  # no look-alike letters (l/1, o/0)


def reset_password(user: User) -> str:
    """Admin reset: give the user a one-time temporary password she must change at next login."""
    import secrets

    temp = "".join(secrets.choice(TEMP_ALPHABET) for _ in range(10))
    user.set_password(temp)
    user.must_change_password = True
    user.session_version = (user.session_version or 1) + 1
    db.session.commit()
    return temp


def change_password(user: User, *, current, new, new2) -> None:
    errors = {}
    if not current or not user.check_password(current):
        errors["current"] = "err.password_current"
    if not new or len(new) < 8 or len(new) > 128:
        errors["password"] = "err.password_len"
    elif new != new2:
        errors["password2"] = "err.password_match"
    elif current and new == current:
        errors["password"] = "err.password_same"
    if errors:
        raise ValidationError(errors)
    user.set_password(new)
    user.must_change_password = False
    user.session_version = (user.session_version or 1) + 1
    db.session.commit()


def set_role(user: User, role: str) -> None:
    if role not in ROLES:
        raise ValidationError({"role": "err.role"})
    user.role = role
    db.session.commit()
