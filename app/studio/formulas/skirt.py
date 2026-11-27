"""TO'G'RI YUBKA (vitochkali, orqada zamokli, belbog'li).

Soddalashtirilgan andoza. Usta tekshiruvidan o'tishi kerak.

Belgilar: Be — bel aylanasi, So — son aylanasi, Sc — son chizig'i chuqurligi, Yu — yubka uzunligi.

ERKINLIK: songa jami 4 sm (har chorakka 1 sm), belga jami 2 sm (har chorakka 0.5 sm).

OLD BO'LAK (yarmi, o'rtasi buklamaga) va ORQA BO'LAK (2 dona, o'rtada zamok uchun chok):
  son kengligi (chorak) = So/4 + 1
  bel kengligi (chorak, tayyor) = Be/4 + 0.5
  farq F = son kengligi − bel kengligi
  yon tomondan torayish = min(F, 2.5);  qolgan qismi vitochka: V = F − yon torayish (0 dan kam bo'lmaydi)
  vitochka uzunligi: oldda 9 sm, orqada 13 sm; vitochka belning chorak kengligining o'rtasida
  etak kengligi = son kengligi (to'g'ri yubka); bel chizig'i yon tomonda 1 sm ko'tariladi (son egriligi uchun)

BELBOG': uzunligi = Be + 2 (erkinlik) + 3 (ustma-ust tushish), tayyor eni 4 sm, kesiladigan eni 8 sm (o'rtasidan buklanadi).
"""
from __future__ import annotations

from .geometry import Piece, bezier
from .measurements import Measurements

HIP_EASE_Q = 1.0
WAIST_EASE_Q = 0.5
SIDE_MAX = 2.5
WAISTBAND_WIDTH = 4.0


def _panel(m: Measurements, *, front: bool):
    hip_w = m.hip / 4 + HIP_EASE_Q
    waist_w = m.waist / 4 + WAIST_EASE_Q
    diff = max(0.0, hip_w - waist_w)
    side_in = min(diff, SIDE_MAX)
    dart = max(0.0, diff - side_in)
    top_w = hip_w - side_in                     # bel chizig'idagi kenglik (vitochka bilan birga)
    rise_side = 1.0                             # yon tomonda bel chizig'i biroz ko'tariladi
    L, H = m.skirt_length, m.hip_depth

    pts, kinds = [], []

    def add(p, kind):
        pts.append(p)
        kinds.append(kind)

    add((0.0, L), "hem")
    add((hip_w, L), "seam")
    add((hip_w, H), "seam")
    for p in bezier((hip_w, H), (hip_w, H * 0.4), (top_w + 0.3, 0.0), (top_w, -rise_side), steps=10)[:-1]:
        add(p, "seam")
    add((top_w, -rise_side), "seam")            # bel chizig'i: yon tomondan o'rtaga
    add((0.0, 0.0), "fold" if front else "seam")  # o'rta chiziq: oldda buklama, orqada chok

    marks = []
    if dart > 0.05:
        cx = top_w / 2
        length = 9.0 if front else 13.0
        marks = [((cx - dart / 2, -rise_side / 2), (cx, length)), ((cx + dart / 2, -rise_side / 2), (cx, length))]
    return pts, kinds, marks, dart


def build(m: Measurements) -> dict:
    f_pts, f_kinds, f_marks, f_dart = _panel(m, front=True)
    b_pts, b_kinds, b_marks, b_dart = _panel(m, front=False)
    band_len = m.waist + 2 + 3
    # Belbog' to'liq (ikki qavat eni = 2 × tayyor eni) to'rtburchak; ip bo'yicha tik chiziladi,
    # lekin ko'ndalang ip bo'yicha ham kesish mumkin (rotatable) — belbog' uchun bu odatiy.
    band = [(0.0, 0.0), (2 * WAISTBAND_WIDTH, 0.0), (2 * WAISTBAND_WIDTH, band_len), (0.0, band_len)]
    hip_w = m.hip / 4 + HIP_EASE_Q
    pieces = [
        Piece("front", "OLD BO'LAK", f_pts, f_kinds, qty=1, on_fold=True, marks=f_marks,
              grain=((hip_w / 2, m.hip_depth + 3), (hip_w / 2, m.skirt_length - 8)),
              notes=["O'rtasi buklamaga qo'yiladi"]),
        Piece("back", "ORQA BO'LAK", b_pts, b_kinds, qty=2, marks=b_marks,
              grain=((hip_w / 2, m.hip_depth + 3), (hip_w / 2, m.skirt_length - 8)),
              notes=["2 dona (juft); o'rta chokka zamok tikiladi"]),
        Piece("band", "BELBOG'", band, ["seam", "seam", "seam", "seam"], qty=1, rotatable=True,
              grain=((WAISTBAND_WIDTH, 3), (WAISTBAND_WIDTH, band_len - 3)),
              notes=["1 dona kerak; o'rtasidan buklab tikiladi, ichiga dublerin yopishtiriladi"]),
    ]
    checks = {"dart_front": round(f_dart, 1), "dart_back": round(b_dart, 1),
              "waistband_len": round(band_len, 1), "hem_circ": round(4 * hip_w, 1)}
    warnings = []
    # To'g'ri yubkada etak aylanasi son aylanasiga yaqin — yurish uchun orqada shlitsa kerak bo'lishi mumkin
    if m.skirt_length - m.hip_depth > 35:
        warnings.append("slit_needed")
    return {"pieces": pieces, "checks": checks, "warnings": warnings}
