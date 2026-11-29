import html

import pytest

from app.studio import simple as S


def cuts_of(catalog, slug, **values):
    item = catalog[slug]
    vals = {f.key: f.default for f in item["fields"]} | values
    return item["cuts"](vals)


def test_every_project_computes_with_defaults():
    for catalog in (S.HOME_ITEMS, S.PATTERNS):
        for slug, item in catalog.items():
            res = S.fabric_layout(cuts_of(catalog, slug), item["width"])
            assert res["length"] > 0 and res["meters_extra"] >= res["meters"], slug


def test_curtain_on_wide_tulle_runs_along_the_rod():
    # 200 cm rod x2 fullness, 2 panels: each 206 x 265; 280 cm tulle -> pieces turned, length = 2 * 206
    res = S.fabric_layout(cuts_of(S.HOME_ITEMS, "parda"), 280)
    assert res["joins"] == [] and res["length"] == 415  # 412 rounded up to 5 cm


def test_curtain_on_narrow_fabric_is_joined_from_drops():
    res = S.fabric_layout(cuts_of(S.HOME_ITEMS, "parda", rod=300, panels=1), 150)
    # 606 x 265 piece: joined from vertical drops (seams top to bottom), each drop 265 long
    assert res["joins"] == [("Parda bo'lagi", 5)]
    assert all(along == 265 and across <= 150 for _, _, _, across, along in res["placements"])


def test_pillowcases_share_fabric_width():
    res = S.fabric_layout(cuts_of(S.HOME_ITEMS, "yostiq", width=50, length=70, count=2), 150)
    # 52 x 165 pieces: two fit side by side across 150 cm
    assert res["length"] == 165


def test_parse_rejects_bad_values():
    fields = S.HOME_ITEMS["yostiq"]["fields"]
    values, errors = S.parse(fields, {"width": "abc", "length": "500", "count": "2"})
    assert set(errors) == {"width", "length"} and values["count"] == 2
    _, errors = S.parse(fields, {"width": "nan", "length": "70", "count": "1"})
    assert "width" in errors


@pytest.mark.parametrize("url", ["/studiya/", "/studiya/olcham-olish", "/studiya/tamirlash",
                                 "/studiya/uy-buyumlari/parda", "/studiya/oddiy-andoza/sumka"])
def test_pages_open(client, url):
    assert client.get(url).status_code == 200


def test_calculation_page_shows_result(client):
    page = html.unescape(client.get(
        "/studiya/uy-buyumlari/dasturxon?length=150&width=90&drop=25&fabric_width=150").get_data(as_text=True))
    assert "Taxminan 2.1 m mato kerak (150 sm enli)" in page and "204 × 144 sm" in page and "<svg" in page


def test_calculation_page_validates(client):
    resp = client.get("/studiya/uy-buyumlari/dasturxon?length=9999&width=90&drop=25&fabric_width=151")
    page = html.unescape(resp.get_data(as_text=True))
    assert resp.status_code == 400 and "oralig'ida" in page and "Mato enini ro'yxatdan tanlang" in page
    assert client.get("/studiya/uy-buyumlari/yoq").status_code == 404


def test_measuring_guide_is_first_and_featured(client):
    page = html.unescape(client.get("/studiya/").get_data(as_text=True))
    feature = page.index("measure-feature")
    assert feature < page.index("Kiyim andozalari") < page.index("Oddiy ko'ylak")
    assert page.count('href="/studiya/olcham-olish"') >= 1
    simple = page[page.index("Oddiy va foydali"):]
    assert "/studiya/olcham-olish" not in simple  # not repeated in the list below
