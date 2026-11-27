"""KLASSIK AYOLLAR SHIMI (to'g'ri, belbog'li).

Juda soddalashtirilgan asos. Shim — eng murakkab kiyimlardan; albatta avval arzon matodan sinov
nusxa tikib, usta bilan tekshiring.

Belgilar: Be — bel, So — son, Ot — o'tirish balandligi, Sh — shim uzunligi, Po — pocha aylanasi.

OLD BO'LAK (2 dona):
  son kengligi = So/4 − 1          (old tomoni orqadan torroq)
  qadam choki chiqishi (old) = So/20 + 0.5
  bel kengligi = Be/4 + 0.5 − 1 (+ burma/vitochka o'rniga yon tomondan shakl beriladi)
  pocha kengligi = Po/2 − 1
ORQA BO'LAK (2 dona):
  son kengligi = So/4 + 1
  qadam choki chiqishi (orqa) = So/10 + 1
  bel kengligi = Be/4 + 0.5 + 1;  orqa o'rtada bel 2.5 sm ko'tariladi (o'tirganda tortmasligi uchun)
  pocha kengligi = Po/2 + 1
CHIZIQLAR: bel y=0; son chizig'i y = Ot × 2/3; o'tirish chizig'i y = Ot;
  tizza y = Ot + (Sh − Ot)/2 − 5;  pocha y = Sh.
  Tizza kengligi = pocha kengligi + 2. Pocha va tizza dazmol chizig'iga nisbatan teng taqsimlanadi.
BELBOG': uzunligi = Be + 2 + 3, tayyor eni 4 sm, kesiladigan eni 8 sm (o'rtasidan buklanadi).
"""
from __future__ import annotations

from .geometry import Piece, bezier
from .measurements import Measurements

WAISTBAND_WIDTH = 4.0
BACK_RISE_UP = 2.5


def _leg(m: Measurements, *, front: bool):
    hip_w = m.hip / 4 + (-1 if front else 1)
    ext = m.hip / 20 + 0.5 if front else m.hip / 10 + 1
    waist_w = m.waist / 4 + 0.5 + (-1 if front else 1)
    hem_w = m.bottom / 2 + (-1 if front else 1)
    knee_w = hem_w + 2
    rise, length = m.rise, m.pants_length
    hip_y = rise * 2 / 3
    knee_y = rise + (length - rise) / 2 - 5
    crease = (hip_w - ext) / 2                  # dazmol chizig'i (x)
    up = BACK_RISE_UP if not front else 0.0
    cf_top = (1.0 if front else 2.5, -up)       # o'rta chokning yuqori nuqtasi

    pts, kinds = [], []

    def add(p, kind):
        pts.append(p)
        kinds.append(kind)

    add((crease - hem_w / 2, length), "hem")                    # pocha: ichki tomondan tashqiga
    add((crease + hem_w / 2, length), "seam")                   # yon chok: pastdan yuqoriga
    add((crease + knee_w / 2, knee_y), "seam")
    add((hip_w, rise), "seam")
    add((hip_w, hip_y), "seam")
    side_top = (cf_top[0] + waist_w, 0.0)
    for p in bezier((hip_w, hip_y), (hip_w, hip_y * 0.4), side_top, steps=8)[:-1]:
        add(p, "seam")
    add(side_top, "seam")                                       # bel chizig'i
    add(cf_top, "seam")                                         # o'rta chok: beldan pastga
    for p in bezier(cf_top, (0.0, hip_y), (0.0, rise), steps=6):
        add(p, "seam")
    for p in bezier((0.0, rise), (-ext * 0.3, rise + 0.2), (-ext, rise), steps=8)[:-1]:
        add(p, "seam")
    add((-ext, rise), "seam")                                   # qadam choki: pastga
    add((crease - knee_w / 2, knee_y), "seam")
    # x>=0 bo'lishi uchun siljitamiz
    dx = ext
    pts = [(x + dx, y + up) for x, y in pts]
    grain = ((crease + dx, rise + 5 + up), (crease + dx, length - 8 + up))
    return pts, kinds, grain, ext


def build(m: Measurements) -> dict:
    f_pts, f_kinds, f_grain, f_ext = _leg(m, front=True)
    b_pts, b_kinds, b_grain, b_ext = _leg(m, front=False)
    band_len = m.waist + 2 + 3
    # Belbog' to'liq (ikki qavat eni = 2 × tayyor eni) to'rtburchak; ip bo'yicha tik chiziladi,
    # lekin ko'ndalang ip bo'yicha ham kesish mumkin (rotatable) — belbog' uchun bu odatiy.
    band = [(0.0, 0.0), (2 * WAISTBAND_WIDTH, 0.0), (2 * WAISTBAND_WIDTH, band_len), (0.0, band_len)]
    pieces = [
        Piece("front", "OLD BO'LAK", f_pts, f_kinds, qty=2, grain=f_grain, notes=["2 dona (juft)", "Dazmol chizig'i — ip yo'nalishi"]),
        Piece("back", "ORQA BO'LAK", b_pts, b_kinds, qty=2, grain=b_grain, notes=["2 dona (juft)"]),
        Piece("band", "BELBOG'", band, ["seam", "seam", "seam", "seam"], qty=1, rotatable=True,
              grain=((WAISTBAND_WIDTH, 3), (WAISTBAND_WIDTH, band_len - 3)),
              notes=["1 dona kerak; o'rtasidan buklab tikiladi"]),
    ]
    checks = {"crotch_ext_front": round(f_ext, 1), "crotch_ext_back": round(b_ext, 1),
              "waistband_len": round(band_len, 1)}
    return {"pieces": pieces, "checks": checks, "warnings": ["test_garment"]}
