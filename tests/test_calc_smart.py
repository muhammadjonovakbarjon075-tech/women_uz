import html

from app.extensions import db
from app.models import Product
from app.services import calc_ai
from app.services.calculator import items_for_goal, parse_input
from decimal import Decimal

from .conftest import make_user

BASE = {"material_cost": "0", "hours_per_item": "2", "hourly_rate": "20000", "monthly_overhead": "100000",
        "items_per_month": "10", "margin_percent": "30"}


def text(resp):
    return html.unescape(resp.get_data(as_text=True))


def test_material_rows_replace_material_cost(app):
    form = dict(BASE, m_name_0="Atlas", m_qty_0="2,5", m_price_0="40000", m_name_1="Ip", m_qty_1="", m_price_1="5000")
    data = parse_input(form)
    assert data.material_cost == Decimal("105000")  # 2.5*40000 + 1*5000


def test_bad_row_is_an_error_on_the_page(client):
    resp = client.post("/kalkulyator/", data=dict(BASE, m_name_0="Atlas", m_qty_0="ikki", m_price_0="40000"))
    assert resp.status_code == 400 and "Materiallar ro'yxatida xato bor" in text(resp)


def test_goal_mode(client):
    assert items_for_goal(Decimal("1000000"), Decimal("30000")) == 34
    assert items_for_goal(Decimal("1000000"), Decimal("0")) is None
    page = text(client.post("/kalkulyator/", data=dict(BASE, material_cost="50000", goal_profit="1 000 000")))
    assert "1 000 000 so'm foyda uchun taxminan" in page


def test_market_range_needs_enough_listings(client, app):
    seller = make_user(phone="+998901234567")
    for price in (100000, 150000):
        db.session.add(Product(seller_id=seller.id, title="Ko'ylak", description="Atlas ko'ylak", category="kiyim",
                               price=price, region="Toshkent shahri", district="Chilonzor", delivery="kelishiladi",
                               telegram="malika_tikuv"))
    db.session.commit()
    page = text(client.post("/kalkulyator/", data=dict(BASE, material_cost="50000", turi="kiyim")))
    assert "Hunarmand bozorida shu turdagi" not in page  # only 2 listings: say nothing
    db.session.add(Product(seller_id=seller.id, title="Ko'ylak 3", description="Atlas ko'ylak", category="kiyim",
                           price=300000, region="Toshkent shahri", district="Chilonzor", delivery="kelishiladi",
                           telegram="malika_tikuv"))
    db.session.commit()
    page = text(client.post("/kalkulyator/", data=dict(BASE, material_cost="50000", turi="kiyim")))
    assert "3 ta e'lon: 100 000 so'm dan 300 000 so'm gacha, o'rtachasi 150 000 so'm" in page


def test_studio_link_prefills_fabric_row(client):
    page = text(client.get("/kalkulyator/?mato=1.35&nom=Bayram ko'ylagi"))
    assert 'value="1.35"' in page and "Mato (metr)" in page and "Tikuv studiyasidan" in page


def test_ai_hidden_without_key_and_draft_sanitized(client, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert "Ro'yxat tuzish" not in text(client.get("/kalkulyator/"))
    d = calc_ai.sanitize({"product": "Atlas ko'ylak", "materials": [
        {"name": "Atlas", "qty": 3, "unit": "metr", "price": 45000.7}, {"name": "", "qty": 1, "price": 1},
        {"name": "Tugma", "qty": -5, "unit": "dona", "price": 1e12}], "hours": 9999})
    assert d["rows"][0] == {"name": "Atlas (metr)", "qty": "3", "price": "45001"}
    assert d["rows"][1] == {"name": "Tugma (dona)", "qty": "1", "price": "0"} and d["hours"] == "1"


def test_ai_draft_fills_the_form(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(calc_ai, "draft", lambda idea: {"product": "Atlas ko'ylak", "hours": "4",
                                                        "rows": [{"name": "Atlas (metr)", "qty": "3", "price": "45000"}]})
    page = text(client.post("/kalkulyator/ai", data={"idea": "atlasdan 10 ta ko'ylak tikmoqchiman"}))
    assert "AI tuzgan qoralama" in page and 'value="Atlas (metr)"' in page and 'value="45000"' in page
    assert 'name="hours_per_item" type="text" value="4"' in page


def test_material_cost_box_shows_list_sum(client):
    page = text(client.post("/kalkulyator/", data=dict(BASE, material_cost="60000", m_name_0="Atlas", m_qty_0="1.35", m_price_0="45000")))
    assert 'name="material_cost" type="text" value="60750"' in page
