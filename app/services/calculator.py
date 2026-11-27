"""Financial calculator for a home business (pricing one product).

Formulas (all money in so'm):
    labour_cost   = hours_per_item * hourly_rate
    overhead_unit = monthly_overhead / items_per_month
    unit_cost     = material_cost + labour_cost + overhead_unit
    suggested     = unit_cost * (1 + margin_percent / 100), rounded up to 500 so'm
    profit_unit   = suggested - unit_cost
    monthly_rev   = suggested * items_per_month
    monthly_profit= profit_unit * items_per_month

The result is an ESTIMATE: it ignores taxes, returns and market prices.
"""
from dataclasses import asdict, dataclass
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal, InvalidOperation

from ..extensions import db
from ..models import CalcResult, User
from . import ValidationError, clean_text

LIMITS = {
    "material_cost": (Decimal("0"), Decimal("100000000")),
    "hours_per_item": (Decimal("0"), Decimal("500")),
    "hourly_rate": (Decimal("0"), Decimal("10000000")),
    "monthly_overhead": (Decimal("0"), Decimal("1000000000")),
    "margin_percent": (Decimal("0"), Decimal("500")),
}
ROUND_TO = Decimal("500")


@dataclass(frozen=True)
class CalcInput:
    material_cost: Decimal
    hours_per_item: Decimal
    hourly_rate: Decimal
    monthly_overhead: Decimal
    items_per_month: int
    margin_percent: Decimal


@dataclass(frozen=True)
class CalcOutput:
    labour_cost: Decimal
    overhead_unit: Decimal
    unit_cost: Decimal
    suggested_price: Decimal
    profit_unit: Decimal
    monthly_revenue: Decimal
    monthly_profit: Decimal

    def as_dict(self):
        return asdict(self)


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def parse_input(form) -> CalcInput:
    errors: dict[str, str] = {}
    values: dict = {}
    for field, (lo, hi) in LIMITS.items():
        raw = str(form.get(field, "")).replace(" ", "").replace(",", ".")
        try:
            value = Decimal(raw)
            if not value.is_finite() or not (lo <= value <= hi):
                raise InvalidOperation
            values[field] = value
        except (InvalidOperation, ValueError):
            errors[field] = "err.number_range"
    try:
        items = int(str(form.get("items_per_month", "")).strip())
        if not (1 <= items <= 100000):
            raise ValueError
        values["items_per_month"] = items
    except ValueError:
        errors["items_per_month"] = "err.items"
    if errors:
        raise ValidationError(errors)
    return CalcInput(**values)


def calculate(data: CalcInput) -> CalcOutput:
    labour = data.hours_per_item * data.hourly_rate
    overhead_unit = data.monthly_overhead / data.items_per_month
    unit_cost = data.material_cost + labour + overhead_unit
    raw_price = unit_cost * (1 + data.margin_percent / 100)
    suggested = (raw_price / ROUND_TO).to_integral_value(rounding=ROUND_CEILING) * ROUND_TO
    profit_unit = suggested - unit_cost
    return CalcOutput(
        labour_cost=_money(labour),
        overhead_unit=_money(overhead_unit),
        unit_cost=_money(unit_cost),
        suggested_price=_money(suggested),
        profit_unit=_money(profit_unit),
        monthly_revenue=_money(suggested * data.items_per_month),
        monthly_profit=_money(profit_unit * data.items_per_month),
    )


def save_result(user: User, label, data: CalcInput, out: CalcOutput) -> CalcResult:
    label = clean_text(label, max_len=80)[:80] or "Hisob"
    row = CalcResult(
        user_id=user.id, label=label,
        material_cost=data.material_cost, hours_per_item=data.hours_per_item,
        hourly_rate=data.hourly_rate, monthly_overhead=data.monthly_overhead,
        items_per_month=data.items_per_month, margin_percent=data.margin_percent,
        unit_cost=out.unit_cost, suggested_price=out.suggested_price,
        monthly_profit=out.monthly_profit,
    )
    db.session.add(row)
    db.session.commit()
    return row
