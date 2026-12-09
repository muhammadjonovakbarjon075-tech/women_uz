import html
import math

import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import MeasurementProfile
from app.studio.formulas import dress, layout as L, measurements as M, pants, skirt
from app.studio.formulas.geometry import Piece, area, bbox, offset_polygon, polyline_length

from .conftest import login


def m(garment, **over):
    v = M.example(garment)
    v.update(over)
    return M.parse(garment, v)


# ---------------------------------------------------------------- geometry

def test_area_and_offset_of_square():
    sq = [(0, 0), (10, 0), (10, 10), (0, 10)]
    assert area(sq) == 100
    out = offset_polygon(sq, [1, 1, 1, 1])
    assert bbox(out) == pytest.approx((-1, -1, 11, 11))
    # fold edge (left) gets no allowance
    out = offset_polygon(sq, [1, 1, 1, 0])
    assert bbox(out) == pytest.approx((0, -1, 11, 11))


def test_offset_independent_of_point_order():
    sq = [(0, 0), (0, 10), (10, 10), (10, 0)]
    assert bbox(offset_polygon(sq, [1, 1, 1, 1])) == pytest.approx((-1, -1, 11, 11))


# ---------------------------------------------------------------- measurements

def test_parse_rejects_out_of_range_and_illogical():
    with pytest.raises(M.MeasurementError) as e:
        M.parse("dress", dict(M.example("dress"), bust="500"))
    assert "bust" in e.value.errors
    with pytest.raises(M.MeasurementError) as e:
        M.parse("skirt", dict(M.example("skirt"), hip="70", waist="100"))
    assert e.value.errors["hip"] == "hip_lt_waist"
    with pytest.raises(M.MeasurementError):
        M.parse("dress", dict(M.example("dress"), bust="abc"))
    assert M.parse("skirt", dict(M.example("skirt"), waist="74,5")).waist == 74.5


# ---------------------------------------------------------------- dress formulas

def test_dress_widths_follow_documented_formulas():
    mm = m("dress")
    r = dress.build(mm, flare=4)
    front = r["pieces"][0]
    x0, y0, x1, y1 = bbox(front.points)
    hip_q = mm.hip / 4 + 1          # So/4 + 4/4
    assert x1 == pytest.approx(hip_q + 4)             # etak = son kengligi + kengayish
    assert y1 == pytest.approx(mm.dress_length)
    assert front.on_fold and front.qty == 1
    assert r["pieces"][2].qty == 2                    # sleeves are a pair


def test_dress_sleeve_cap_matches_armhole_plus_ease():
    for bust, bicep in ((84, 26), (92, 28), (104, 32), (120, 37)):
        r = dress.build(m("dress", bust=bust, bicep=bicep))
        c = r["checks"]
        assert c["sleeve_cap_len"] == pytest.approx(c["armhole_len"] + dress.SLEEVE_CAP_EASE, abs=0.3)
        assert 36 <= c["armhole_len"] <= 60
        assert 8 <= c["sleeve_cap_height"] <= 20


def test_dress_warns_when_neck_too_small_to_pull_over_head():
    r = dress.build(m("dress"))
    assert "neck_small" in r["warnings"]


# ---------------------------------------------------------------- skirt formulas

def test_skirt_darts_and_waist():
    mm = m("skirt", waist=70, hip=100)
    r = skirt.build(mm)
    hip_q, waist_q = 100 / 4 + 1, 70 / 4 + 0.5
    diff = hip_q - waist_q                       # 8
    assert r["checks"]["dart_front"] == pytest.approx(diff - 2.5)
    # finished waist = 4 × (top width − dart) ≈ waist + 2
    front = r["pieces"][0]
    top_w = min(front.points, key=lambda pt: (pt[1], -pt[0]))[0]  # side-waist corner (highest point)
    assert 4 * (top_w - r["checks"]["dart_front"]) == pytest.approx(70 + 2, abs=0.01)
    assert r["checks"]["waistband_len"] == 75


def test_skirt_no_dart_when_hip_close_to_waist():
    r = skirt.build(m("skirt", waist=90, hip=95))
    assert r["checks"]["dart_front"] == 0 and r["pieces"][0].marks == []


# ---------------------------------------------------------------- pants formulas

def test_pants_crotch_extensions_and_lengths():
    mm = m("pants", hip=100)
    r = pants.build(mm)
    assert r["checks"]["crotch_ext_front"] == pytest.approx(100 / 20 + 0.5)
    assert r["checks"]["crotch_ext_back"] == pytest.approx(100 / 10 + 1)
    front, back = r["pieces"][0], r["pieces"][1]
    assert bbox(front.points)[3] - bbox(front.points)[1] == pytest.approx(mm.pants_length)
    assert bbox(back.points)[3] - bbox(back.points)[1] == pytest.approx(mm.pants_length + pants.BACK_RISE_UP)
    assert "test_garment" in r["warnings"]


# ---------------------------------------------------------------- layout

def test_layout_simple_rectangles():
    a = Piece("a", "A", [(0, 0), (20, 0), (20, 50), (0, 50)], ["seam"] * 4, qty=1)
    res = L.layout([a], fabric_width=150, folded=False, seam=0, hem=0)
    assert res["length_cm"] == math.ceil((50 + L.GAP + L.END_ALLOW) / 5) * 5 or res["length_cm"] == 60
    assert 0 < res["waste_pct"] < 100


def test_folded_pair_cut_once_and_fold_piece_on_fold():
    pair = Piece("p", "P", [(0, 0), (20, 0), (20, 40), (0, 40)], ["seam"] * 4, qty=2)
    fold = Piece("f", "F", [(0, 0), (20, 0), (20, 40), (0, 40)], ["seam", "seam", "seam", "fold"], qty=1, on_fold=True)
    res = L.layout([pair, fold], fabric_width=100, folded=True, seam=1, hem=1)
    placed = {p.piece.key: p for p in res["placed"]}
    assert len(res["placed"]) == 2
    assert placed["f"].x == 0                       # on the fold
    single = L.layout([pair, fold], fabric_width=100, folded=False, seam=1, hem=1)
    assert len(single["placed"]) == 3               # pair twice, fold piece opened once
    opened = [p for p in single["placed"] if p.full_from_fold][0]
    assert opened.w == pytest.approx(2 * (20 + 1))  # no allowance on the fold edge, doubled


def test_piece_wider_than_fabric_raises():
    wide = Piece("w", "W", [(0, 0), (200, 0), (200, 10), (0, 10)], ["seam"] * 4)
    with pytest.raises(L.LayoutError):
        L.layout([wide], fabric_width=150, folded=False)


def _inside(pt, poly):
    """Nuqta ko'pburchak ichidami (ray casting)."""
    x, y = pt
    inside = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def _assert_no_overlap(res, label):
    """Bo'laklarning haqiqiy konturlari ustma-ust tushmaydi va mato ichida qoladi (0.5 sm to'r bilan tekshiriladi)."""
    placed = res["placed"]
    for p in placed:
        for x, y in p.outline:
            assert -1e-6 <= x <= res["usable_width"] + 1e-6 and y >= -1e-6, label
    for i, a in enumerate(placed):
        for b in placed[i + 1:]:
            x0, y0 = max(a.x, b.x), max(a.y, b.y)
            x1, y1 = min(a.x + a.w, b.x + b.w), min(a.y + a.h, b.y + b.h)
            if x1 <= x0 or y1 <= y0:
                continue
            yy = y0 + 0.25
            while yy < y1:
                xx = x0 + 0.25
                while xx < x1:
                    assert not (_inside((xx, yy), a.outline) and _inside((xx, yy), b.outline)), (label, a.piece.key, b.piece.key)
                    xx += 0.5
                yy += 0.5


def test_pieces_never_overlap_and_stay_inside():
    for garment, mod in (("dress", dress), ("skirt", skirt), ("pants", pants)):
        pieces = mod.build(m(garment))["pieces"]
        for width in (90, 110, 140, 150, 160):
            for folded in (True, False):
                for directional in (False, True):
                    try:
                        res = L.layout(pieces, fabric_width=width, folded=folded, directional=directional)
                    except L.LayoutError:
                        continue
                    _assert_no_overlap(res, (garment, width, folded, directional))


def test_fold_pieces_stay_on_the_fold():
    for garment, mod in (("dress", dress), ("skirt", skirt)):
        res = L.layout(mod.build(m(garment))["pieces"], fabric_width=150, folded=True)
        for p in res["placed"]:
            if p.piece.on_fold:
                assert abs(p.x) < 1e-6 and min(x for x, _ in p.outline) < 1e-6


def test_shape_nesting_never_uses_more_fabric_and_often_less():
    saved = 0
    for garment, mod in (("dress", dress), ("pants", pants)):
        pieces = mod.build(m(garment))["pieces"]
        for width in (110, 140, 150, 160):
            for folded in (True, False):
                try:
                    box = L.layout(pieces, fabric_width=width, folded=folded, shapes=False)
                except L.LayoutError:
                    continue
                shape = L.layout(pieces, fabric_width=width, folded=folded)
                assert shape["length_cm"] <= box["length_cm"]
                saved += box["length_cm"] - shape["length_cm"]
    assert saved >= 50  # e.g. trousers on 140 cm single layer: 220 -> 130 cm


def test_directional_fabric_is_never_flipped():
    pieces = pants.build(m("pants"))["pieces"]
    res = L.layout(pieces, fabric_width=140, folded=False, directional=True)
    assert not any(p.flipped for p in res["placed"])
    free = L.layout(pieces, fabric_width=140, folded=False)
    assert free["length_cm"] <= res["length_cm"]


def test_wider_fabric_never_needs_more():
    pieces = dress.build(m("dress"))["pieces"]
    rows = L.best_for_widths(pieces, (110, 150))
    assert rows[1]["length_m"] <= rows[0]["length_m"]


def test_waistband_may_rotate_but_body_pieces_never():
    pieces = pants.build(m("pants"))["pieces"]
    res = L.layout(pieces, fabric_width=150, folded=False)
    for p in res["placed"]:
        if p.rotated:
            assert p.piece.rotatable


# ---------------------------------------------------------------- web

FORM = {"bust": "92", "waist": "74", "hip": "100", "back_length": "39", "shoulder": "38", "neck": "36", "bicep": "28",
        "dress_length": "100", "sleeve_length": "58", "height": "164", "fabric_width": "150", "fold_mode": "auto",
        "seam": "1", "hem": "3", "flare": "4"}


def test_studio_pages(client):
    for url in ("/studiya/", "/studiya/kuylak", "/studiya/yubka", "/studiya/shim", "/studiya/formulalar"):
        assert client.get(url).status_code == 200
    assert client.get("/studiya/palto").status_code == 404
    assert "So/4 + 4/4" in client.get("/studiya/formulalar").get_data(as_text=True)


def test_studio_calculation_page(client):
    resp = client.post("/studiya/kuylak", data=FORM)
    body = resp.get_data(as_text=True)
    assert resp.status_code == 200
    assert "<svg" in body and "layout-svg" in body and "data-studio3d" in body
    assert "Noldan tayyor kiyimgacha" in body


def test_studio_validation_error(client):
    resp = client.post("/studiya/kuylak", data=dict(FORM, bust="5"))
    assert resp.status_code == 400 and "60–160" in resp.get_data(as_text=True)


def test_studio_custom_narrow_fabric_message(client):
    resp = client.post("/studiya/kuylak", data=dict(FORM, fabric_width="custom", fabric_width_custom="60"))
    assert resp.status_code == 200 and "sig'maydi" in resp.get_data(as_text=True).replace("&#39;", "'")


def test_pattern_pdf(client):
    for slug, form in (("kuylak", FORM),
                       ("yubka", {"waist": "74", "hip": "100", "hip_depth": "20", "skirt_length": "60", "height": "164"}),
                       ("shim", {"waist": "74", "hip": "100", "rise": "26", "pants_length": "100", "bottom": "40", "height": "164"})):
        resp = client.post(f"/studiya/{slug}/andoza.pdf", data=form)
        assert resp.status_code == 200 and resp.data.startswith(b"%PDF"), slug
    assert client.post("/studiya/kuylak/andoza.pdf", data=dict(FORM, bust="x")).status_code == 400


def test_save_and_delete_profile(client, user):
    assert client.post("/studiya/olchamlar", data=FORM).status_code == 302  # anonymous -> login
    assert db.session.scalar(select(MeasurementProfile)) is None
    login(client)
    client.post("/studiya/olchamlar", data=dict(FORM, label="O'zim", back="/studiya/kuylak"))
    prof = db.session.scalar(select(MeasurementProfile))
    assert prof.label == "O'zim" and prof.data["bust"] == 92
    page = client.get(f"/studiya/kuylak?profil={prof.id}").get_data(as_text=True)
    assert 'value="92' in page
    client.post(f"/studiya/olchamlar/{prof.id}/ochirish", data={"back": "/studiya/kuylak"})
    assert db.session.scalar(select(MeasurementProfile)) is None


def test_cannot_load_or_delete_others_profile(client, user):
    from .conftest import make_user
    other = make_user(phone="+998935557777")
    prof = MeasurementProfile(user_id=other.id, label="Begona", data={"bust": 120})
    db.session.add(prof)
    db.session.commit()
    login(client)
    assert 'value="120' not in client.get(f"/studiya/kuylak?profil={prof.id}").get_data(as_text=True)
    assert client.post(f"/studiya/olchamlar/{prof.id}/ochirish").status_code == 404


def test_old_upcoming_links_redirect(client):
    assert client.get("/bolim/tikuv-studiyasi").headers["Location"].endswith("/studiya/")
    assert client.get("/bolim/mahalla").headers["Location"].endswith("/mahalla/")
    assert client.get("/bolim/imkoniyatlar").headers["Location"].endswith("/imkoniyatlar/")


def test_polyline_length():
    assert polyline_length([(0, 0), (3, 4), (3, 10)]) == 11


def test_fitted_dress_waist_follows_measurements():
    mm = m("dress")
    side, dart = dress.waist_shaping(mm)
    built = dress.build(mm, fitted=True)
    # four quarters: bust + ease minus all shaping = waist + 4 cm ease
    q = mm.bust / 4 + dress.BUST_EASE / 4
    assert abs(4 * (q - side - dart) - (mm.waist + dress.WAIST_EASE)) < 0.05 or dart == dress.MAX_WAIST_DART
    front, back = built["pieces"][:2]
    assert len(front.marks) == 4 and len(back.marks) == 4  # diamond darts
    assert built["warnings"] == ["side_zip"] and built["checks"]["waist_dart"] == round(dart, 1)
    loose = dress.build(mm)
    assert loose["pieces"][0].marks == [] and "waist_dart" not in loose["checks"]


def test_fitted_dress_steps_and_page(client):
    data = dict(FORM, silhouette="fitted")
    page = html.unescape(client.post("/studiya/kuylak", data=data).data.decode())
    assert "Bel vitochkalari" in page and "Kiyib ko'rish (primerka)" in page and "Yashirin zamok (35–40 sm)" in page
    assert "Yon choklar va zamok" in page
    titles = ("Belgilar", "Bel vitochkalari", "Kiyib ko'rish (primerka)", "Yon choklar va zamok", "Etak va yeng uchi")
    order = [page.index(f"<strong>{s}.</strong>") for s in titles]
    assert order == sorted(order)
    pdf = client.post("/studiya/kuylak/andoza.pdf", data=data)
    assert pdf.status_code == 200 and pdf.data[:4] == b"%PDF"


def test_fitted_dress_warns_when_darts_cannot_reach_the_waist():
    vals = {k: FORM[k] for k in M.GARMENT_FIELDS["dress"]}
    big = M.parse("dress", dict(vals, bust="120", waist="70", hip="110"))
    assert "fit_limited" in dress.build(big, fitted=True)["warnings"]
    assert "fit_limited" not in dress.build(m("dress"), fitted=True)["warnings"]
