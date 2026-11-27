"""Order board: plain job postings and applications.

Deliberately NO "smart contract" or "guaranteed payment" logic. Payment protection
needs a real payment provider and a legal basis; until then the platform only
connects people and says so openly.
"""
from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import ORDER_CATEGORIES, Application, Order, User
from . import ValidationError, clean_text
from .auth import REGIONS

MAX_BUDGET = 1_000_000_000


def list_open_orders(*, category: str | None = None, region: str | None = None, limit: int = 50):
    stmt = select(Order).where(Order.status == "open").order_by(Order.created_at.desc())
    if category in ORDER_CATEGORIES:
        stmt = stmt.where(Order.category == category)
    if region in REGIONS:
        stmt = stmt.where(Order.region == region)
    return db.session.scalars(stmt.limit(limit)).all()


def create_order(author: User, *, title, description, category, region, budget, deadline) -> Order:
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

    if errors:
        raise ValidationError(errors)

    order = Order(
        title=title, description=description, category=category, region=region,
        budget=budget_value, deadline=deadline_value, author=author,
    )
    db.session.add(order)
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
    order.status = "closed"
    db.session.commit()
