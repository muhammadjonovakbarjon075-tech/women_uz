import html
from decimal import Decimal

import pytest

from app.extensions import db
from app.models import CalcResult
from app.services import ValidationError
from app.services.calculator import CalcInput, calculate, parse_input

from .conftest import login


def _input(**over):
    base = dict(material_cost=Decimal("60000"), hours_per_item=Decimal("3"), hourly_rate=Decimal("15000"),
                monthly_overhead=Decimal("200000"), items_per_month=20, margin_percent=Decimal("30"))
    base.update(over)
    return CalcInput(**base)


def test_calculate_known_values():
    out = calculate(_input())
    # 60 000 + 3*15 000 + 200 000/20 = 115 000
    assert out.unit_cost == Decimal("115000")
    # 115 000 * 1.3 = 149 500 -> already a multiple of 500
    assert out.suggested_price == Decimal("149500")
    assert out.profit_unit == Decimal("34500")
    assert out.monthly_revenue == Decimal("2990000")
    assert out.monthly_profit == Decimal("690000")


def test_price_rounds_up_to_500():
    out = calculate(_input(material_cost=Decimal("60001")))
    assert out.suggested_price % 500 == 0
    assert out.suggested_price >= out.unit_cost * Decimal("1.3")


def test_zero_margin_zero_profit():
    out = calculate(_input(margin_percent=Decimal("0")))
    assert out.suggested_price == out.unit_cost  # 115 000 is a multiple of 500
    assert out.monthly_profit == 0


@pytest.mark.parametrize("field,value", [
    ("material_cost", "-1"), ("material_cost", "abc"), ("items_per_month", "0"),
    ("items_per_month", "2.5"), ("margin_percent", "9999"), ("hourly_rate", "NaN"),
    ("hours_per_item", "Infinity"),
])
def test_parse_input_rejects_bad_values(field, value):
    form = {"material_cost": "1", "hours_per_item": "1", "hourly_rate": "1",
            "monthly_overhead": "0", "items_per_month": "1", "margin_percent": "10"}
    form[field] = value
    with pytest.raises(ValidationError) as exc:
        parse_input(form)
    assert field in exc.value.errors


def test_parse_accepts_spaces_and_commas():
    data = parse_input({"material_cost": "60 000", "hours_per_item": "2,5", "hourly_rate": "15000",
                        "monthly_overhead": "0", "items_per_month": "10", "margin_percent": "20"})
    assert data.material_cost == Decimal("60000")
    assert data.hours_per_item == Decimal("2.5")


def test_calculator_page_shows_result_and_estimate_warning(client):
    resp = client.post("/kalkulyator/", data={
        "material_cost": "60000", "hours_per_item": "3", "hourly_rate": "15000",
        "monthly_overhead": "200000", "items_per_month": "20", "margin_percent": "30"})
    body = html.unescape(resp.get_data(as_text=True))
    assert resp.status_code == 200
    assert "149 500 so'm" in body
    assert "taxminiy" in body


def test_calculator_save_requires_login(client, user):
    data = {"material_cost": "60000", "hours_per_item": "3", "hourly_rate": "15000",
            "monthly_overhead": "200000", "items_per_month": "20", "margin_percent": "30",
            "save": "yes", "label": "Ko'ylak"}
    client.post("/kalkulyator/", data=data)
    assert db.session.scalars(db.select(CalcResult)).first() is None
    login(client)
    client.post("/kalkulyator/", data=data)
    row = db.session.scalars(db.select(CalcResult)).one()
    assert row.label == "Ko'ylak" and row.suggested_price == Decimal("149500")
