"""Order board: plain job postings and applications.

Deliberately NO "smart contract" or "guaranteed payment" logic. Payment protection
needs a real payment provider and a legal basis; until then the platform only
connects people and says so openly.
"""
from datetime import date, datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import ORDER_CATEGORIES, Application, Craft, Lesson, LessonProgress, Order, OrderEvent, OrderPhoto, User
from . import ValidationError, clean_text
from .auth import REGIONS

MAX_BUDGET = 1_000_000_000
MAX_PHOTOS = 3


def _now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _int(raw):
    try:
        value = int(str(raw).replace(" ", ""))
        return value if 0 <= value <= MAX_BUDGET else None
    except (TypeError, ValueError):
        return None


def list_open_orders(*, category: str | None = None, region: str | None = None, budget_from=None, budget_to=None,
                     until=None, limit: int = 50):
    stmt = select(Order).where(Order.status == "open").order_by(Order.created_at.desc())
    if category in ORDER_CATEGORIES:
        stmt = stmt.where(Order.category == category)
    if region in REGIONS:
        stmt = stmt.where(Order.region == region)
    lo, hi = _int(budget_from) if budget_from else None, _int(budget_to) if budget_to else None
    if lo is not None:
        stmt = stmt.where(Order.budget >= lo)
    if hi is not None:
        stmt = stmt.where(Order.budget <= hi)
    if until:
        try:
            stmt = stmt.where(Order.deadline.is_not(None), Order.deadline <= date.fromisoformat(until))
        except ValueError:
            pass
    return db.session.scalars(stmt.limit(limit)).all()


def _event(order: Order, kind: str, actor: User | None) -> None:
    db.session.add(OrderEvent(order=order, kind=kind, actor_id=actor.id if actor else None))


def create_order(author: User, *, title, description, category, region, budget, deadline, photos=()) -> Order:
    errors: dict[str, str] = {}
    title = clean_text(title, max_len=120)
    description = (description or "").strip()

    if not (5 <= len(title) <= 120):
        errors["title"] = "err.title"
    if not (20 <= len(description) <= 3000):
        errors["description"] = "err.description"
    if category not in ORDER_CATEGORIES:
        errors["category"] = "err.category"
    if region not in REGIONS:
        errors["region"] = "err.region"

    budget_value = None
    if budget not in (None, ""):
        try:
            budget_value = int(str(budget).replace(" ", ""))
            if not (0 < budget_value <= MAX_BUDGET):
                raise ValueError
        except ValueError:
            errors["budget"] = "err.budget"

    deadline_value = None
    if deadline:
        try:
            deadline_value = date.fromisoformat(deadline)
            if deadline_value < date.today():
                errors["deadline"] = "err.deadline_past"
        except ValueError:
            errors["deadline"] = "err.deadline"

    from .market import _photo_bytes
    images = []
    for upload in [p for p in (photos or []) if p is not None and getattr(p, "filename", "")][:MAX_PHOTOS + 1]:
        try:
            data = _photo_bytes(upload)
        except ValidationError as exc:
            errors["photos"] = exc.errors.get("photos", "err.market_photo_format")
            break
        if data:
            images.append(data)
    if len(images) > MAX_PHOTOS:
        errors["photos"] = "err.order_photos_many"

    if errors:
        raise ValidationError(errors)

    order = Order(
        title=title, description=description, category=category, region=region,
        budget=budget_value, deadline=deadline_value, author=author,
    )
    db.session.add(order)
    for i, data in enumerate(images):
        db.session.add(OrderPhoto(order=order, position=i, webp=data))
    _event(order, "created", author)
    db.session.commit()
    return order


def apply_to_order(order: Order, user: User, *, message) -> Application:
    message = (message or "").strip()
    if order.status != "open":
        raise ValidationError({"message": "err.order_closed"})
    if order.author_id == user.id:
        raise ValidationError({"message": "err.own_order"})
    if not (10 <= len(message) <= 1000):
        raise ValidationError({"message": "err.app_message"})

    application = Application(order=order, user=user, message=message)
    db.session.add(application)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ValidationError({"message": "err.already_applied"}) from None
    return application


def close_order(order: Order, user: User) -> None:
    if order.author_id != user.id and not user.has_role("admin"):
        raise PermissionError
    if order.status in ("done", "closed"):
        return
    order.status = "closed"
    _event(order, "closed", user)
    db.session.commit()


def choose(order: Order, user: User, application_id: int) -> None:
    """The author agrees with one applicant: the order leaves the board, both now see each other's phone."""
    if order.author_id != user.id:
        raise PermissionError
    if order.status != "open":
        raise ValidationError({"status": "err.order_not_open"})
    app_ = next((a for a in order.applications if a.id == application_id), None)
    if app_ is None:
        raise ValidationError({"status": "err.order_no_application"})
    order.chosen_id, order.status = app_.user_id, "agreed"
    _event(order, "chosen", user)
    db.session.commit()


def unchoose(order: Order, user: User) -> None:
    """Back to the board if the agreement did not work out."""
    if order.author_id != user.id:
        raise PermissionError
    if order.status != "agreed":
        raise ValidationError({"status": "err.order_not_agreed"})
    order.chosen_id, order.status = None, "open"
    _event(order, "unchosen", user)
    db.session.commit()


def mark_done(order: Order, user: User) -> None:
    if order.author_id != user.id:
        raise PermissionError
    if order.status != "agreed":
        raise ValidationError({"status": "err.order_not_agreed"})
    order.status = "done"
    _event(order, "done", user)
    db.session.commit()


def can_see_history(order: Order, user) -> bool:
    return user.is_authenticated and user.id in (order.author_id, order.chosen_id)


# ---------------------------------------------------------------- "Sizga mos buyurtmalar"

def user_categories(user: User) -> set[str]:
    """Order kinds that suit a performer: crafts she studied in the Akademiya (lessons passed)."""
    slugs = db.session.scalars(
        select(Craft.slug).join(Lesson, Lesson.craft_id == Craft.id)
        .join(LessonProgress, LessonProgress.lesson_id == Lesson.id)
        .where(LessonProgress.user_id == user.id).distinct()).all()
    return {s for s in slugs if s in ORDER_CATEGORIES}


def matching_orders(user: User, *, only_new: bool = False, limit: int = 30):
    cats = user_categories(user)
    if not cats:
        return []
    stmt = select(Order).where(Order.status == "open", Order.author_id != user.id, Order.category.in_(cats))
    if user.region:
        stmt = stmt.where(Order.region == user.region)
    if only_new and user.orders_seen_at:
        stmt = stmt.where(Order.created_at > user.orders_seen_at)
    return db.session.scalars(stmt.order_by(Order.created_at.desc()).limit(limit)).all()


def new_matching_count(user: User) -> int:
    if not user.is_authenticated:
        return 0
    return len(matching_orders(user, only_new=True))


def mark_matches_seen(user: User) -> None:
    user.orders_seen_at = _now()
    db.session.commit()
