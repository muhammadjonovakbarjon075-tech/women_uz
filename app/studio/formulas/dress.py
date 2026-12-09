"""ODDIY KO'YLAK (keng, vitochkasiz, A-siluet, o'tkaziladigan yengli).

Bu boshlovchilar uchun soddalashtirilgan andoza. Usta tekshiruvidan o'tishi kerak.

Belgilar: Ko — ko'krak aylanasi, Be — bel, So — son, Do — orqa uzunligi belgacha,
Ye — yelka kengligi, Bo — bo'yin aylanasi, Bi — bilak aylanasi, Ku — ko'ylak uzunligi, Yu — yeng uzunligi.

ERKINLIK QO'SHIMCHALARI (kiyim tanaga yopishmasligi uchun):
  ko'krakka jami 6 sm, songa jami 4 sm, bilakka 6 sm.

OLD VA ORQA BO'LAK (har biri yarmi chiziladi, o'rtasi buklamaga qo'yiladi):
  chorak kenglik (ko'krak chizig'ida) = Ko/4 + 6/4
  ko'krak (yeng o'mizi) chizig'i chuqurligi (bo'yindan) = Ko/8 + 10.5  (yelkadan taxminan 18–20 sm)
  bel chizig'i = Do;  son chizig'i = Do + 20;  etak = Ku
  bel kengligi = chorak kenglik dan ko'pi bilan 1.5 sm kam (keng ko'ylak, deyarli tekis)
  son kengligi = max(So/4 + 4/4, bel kengligi)
  etak kengligi = son kengligi + kengayish (namuna: 4 sm)
  bo'yin o'mizi kengligi = Bo/6 + 0.5
  bo'yin chuqurligi: oldda Bo/6 + 2, orqada 2
  yelka: yelka uchi x = Ye/2, yelka qiyaligi 3.5 sm pastga
  yeng o'mizi — yelka uchidan ko'krak chizig'idagi yon nuqtagacha egri chiziq (oldda chuqurroq)

BELGA MOSLANGAN (vitochkali) VARIANT:
  bel chorak kengligi maqsadi = Be/4 + 1 (belga jami 4 sm erkinlik)
  ortiqcha = chorak kenglik − maqsad; yon chokdan ko'pi bilan 2.5 sm olinadi,
  qolgani (ko'pi bilan 4 sm) old va orqadagi rombsimon bel vitochkasiga beriladi.
  old vitochka: o'rtadan Ko/10 + 0.5 sm, ko'krak chizig'idan 2 sm pastdan belgacha va beldan 14 sm pastgacha;
  orqa vitochka: chorak kenglikning o'rtasida, beldan 16 sm yuqoridan 16 sm pastgacha.
  Ko'ylak boshdan o'tishi uchun chap yon chokka 35–40 sm yashirin zamok qo'yiladi.

YENG (2 dona, juft):
  yeng kengligi = Bi + 6
  yeng uchi kengligi = yeng kengligi × 0.75
  yeng boshi balandligi shunday tanlanadiki, yeng boshi uzunligi = old + orqa o'miz uzunligi + 2 sm
  (yeng boshini o'mizga «yig'ib» tikish uchun 2 sm qo'shimcha).
"""
from __future__ import annotations

from .geometry import Piece, bezier, polyline_length
from .measurements import Measurements

BUST_EASE = 6.0
HIP_EASE = 4.0
BICEP_EASE = 6.0
SHOULDER_DROP = 3.5
HIP_BELOW_WAIST = 20.0
SLEEVE_CAP_EASE = 2.0


WAIST_EASE = 4.0
MAX_SIDE_SHAPING = 2.5
MAX_WAIST_DART = 4.0


def waist_shaping(m: Measurements) -> tuple[float, float]:
    """Belga moslangan variant: (yon chokdan olinadigan, vitochka kengligi) — bitta chorak uchun, sm."""
    excess = waist_excess(m)
    side = min(excess, MAX_SIDE_SHAPING)
    return side, min(max(0.0, excess - side), MAX_WAIST_DART)


def waist_excess(m: Measurements) -> float:
    """Ko'krak va bel orasidagi farq (bitta chorak uchun), uni yon chok va vitochka olishi kerak."""
    return max(0.0, (m.bust / 4 + BUST_EASE / 4) - (m.waist / 4 + WAIST_EASE / 4))


def _body(m: Measurements, *, front: bool, flare: float, fitted: bool = False):
    """Old yoki orqa bo'lak konturi. Qaytaradi: (nuqtalar, qirra turlari, o'miz nuqtalari, bo'yin, vitochka chiziqlari)."""
    q = m.bust / 4 + BUST_EASE / 4
    chest_y = m.bust / 8 + 10.5
    waist_y = m.back_length
    hip_y = m.back_length + HIP_BELOW_WAIST
    hem_y = m.dress_length
    marks = []
    if fitted:
        side, dart = waist_shaping(m)
        waist_w = q - side
        if dart >= 0.3:
            cx = min(m.bust / 10 + 0.5, q * 0.55) if front else q * 0.5
            top = (cx, chest_y + 2 if front else waist_y - 16)
            bot = (cx, waist_y + (14 if front else 16))
            left, right = (cx - dart / 2, waist_y), (cx + dart / 2, waist_y)
            marks = [(top, left), (left, bot), (top, right), (right, bot)]
    else:
        waist_w = q - min(1.5, max(0.0, q - (m.waist / 4 + 1.5)))
    hip_w = max(m.hip / 4 + HIP_EASE / 4, waist_w)
    hem_w = hip_w + flare
    neck_w = m.neck / 6 + 0.5
    neck_d = m.neck / 6 + 2 if front else 2.0
    sh = (m.shoulder / 2, SHOULDER_DROP)

    # Yeng o'mizi: oldda chuqurroq botiq
    inset = 1.5 if front else 0.8
    armhole = [sh] + bezier(sh, (sh[0] - inset, chest_y - 3), (q - 2.5, chest_y), (q, chest_y), steps=14)

    pts, kinds = [], []

    def add(p, kind):
        pts.append(p)
        kinds.append(kind)

    # boshlanish: oldingi o'rta, etakda; soat strelkasiga qarshi emas — tartib muhim emas, offset o'zi aniqlaydi
    add((0.0, hem_y), "hem")                       # etak: o'rtadan yon tomonga
    add((hem_w, hem_y), "seam")                    # yon chok: etakdan songa
    add((hip_w, hip_y), "seam")
    add((waist_w, waist_y), "seam")
    for p in reversed(armhole[1:]):                # o'miz: yon tomondan yelkaga (teskari)
        add(p, "seam")
    add(sh, "seam")                                # yelka choki
    neck = [(neck_w, 0.0)] + bezier((neck_w, 0.0), (neck_w, neck_d * 0.9), (neck_w * 0.4, neck_d), (0.0, neck_d), steps=10)
    for p in neck:
        add(p, "seam")
    kinds[-1] = "fold"                             # oxirgi nuqtadan boshlanishga: o'rta chiziq — buklama
    return pts, kinds, armhole, neck, marks


def build(m: Measurements, *, flare: float = 4.0, sleeveless: bool = False, fitted: bool = False) -> dict:
    front_pts, front_kinds, front_arm, front_neck, front_marks = _body(m, front=True, flare=flare, fitted=fitted)
    back_pts, back_kinds, back_arm, back_neck, back_marks = _body(m, front=False, flare=flare, fitted=fitted)
    armhole_len = polyline_length(front_arm) + polyline_length(back_arm)

    sleeve_w = m.bicep + BICEP_EASE
    cuff_w = sleeve_w * 0.75
    target = armhole_len + SLEEVE_CAP_EASE

    def cap_points(h: float):
        left, top, right = (0.0, h), (sleeve_w / 2, 0.0), (sleeve_w, h)
        first = bezier(left, (sleeve_w * 0.2, h * 0.9), (sleeve_w * 0.3, 0.0), top, steps=12)
        second = bezier(top, (sleeve_w * 0.7, 0.0), (sleeve_w * 0.8, h * 0.9), right, steps=12)
        return [left] + first + second

    lo, hi = 3.0, max(4.0, m.sleeve_length - 5)
    for _ in range(40):  # yeng boshi balandligini binar qidiruv bilan topamiz
        mid = (lo + hi) / 2
        if polyline_length(cap_points(mid)) < target:
            lo = mid
        else:
            hi = mid
    cap_h = (lo + hi) / 2
    cap = cap_points(cap_h)
    cap_len = polyline_length(cap)
    off = (sleeve_w - cuff_w) / 2
    sleeve_pts = cap + [(sleeve_w - off, m.sleeve_length), (off, m.sleeve_length)]
    sleeve_kinds = ["seam"] * (len(cap) - 1) + ["seam", "hem", "seam"]

    front = Piece("front", "OLD BO'LAK", front_pts, front_kinds, qty=1, on_fold=True,
                  grain=((m.bust / 8, m.bust / 8 + 12), (m.bust / 8, m.dress_length - 15)),
                  notes=["O'rtasi buklamaga qo'yiladi"], marks=front_marks)
    back = Piece("back", "ORQA BO'LAK", back_pts, back_kinds, qty=1, on_fold=True,
                 grain=((m.bust / 8, m.bust / 8 + 12), (m.bust / 8, m.dress_length - 15)),
                 notes=["O'rtasi buklamaga qo'yiladi"], marks=back_marks)
    sleeve = Piece("sleeve", "YENG", sleeve_pts, sleeve_kinds, qty=2,
                   grain=((sleeve_w / 2, cap_h + 3), (sleeve_w / 2, m.sleeve_length - 5)),
                   notes=["2 dona (juft) kesiladi"])

    # bo'yin o'mizining to'liq aylanasi: (old yarmi + orqa yarmi) × 2.
    # Boshdan o'tishi uchun taxminan 56–60 sm kerak; aks holda kesik/zamok kerak.
    neck_opening = round(2 * (polyline_length(front_neck) + polyline_length(back_neck)), 1)
    if fitted:
        # belga moslangan ko'ylak yon zamok orqali kiyiladi, shuning uchun bo'yin o'mizi haqida ogohlantirish kerak emas
        warnings = ["side_zip"]
        side, dart = waist_shaping(m)
        if waist_excess(m) - side - dart > 1.0:  # bel tanadan 4 sm dan ko'proq bo'sh qoladi
            warnings.append("fit_limited")
    else:
        warnings = ["neck_small"] if neck_opening < 56 else []
    extra = {}
    if fitted:
        side, dart = waist_shaping(m)
        extra = {"waist_side": round(side, 1), "waist_dart": round(dart, 1) if dart >= 0.3 else 0.0}
    if sleeveless:
        # Yengsiz: qo'ltiq o'mizlari qiyiq tasma (beyka) bilan ishlov beriladi, yeng bo'lagi kesilmaydi.
        return {"pieces": [front, back], "warnings": warnings,
                "checks": {"armhole_len": round(armhole_len, 1), "neck_opening": neck_opening, **extra}}

    checks = {
        "armhole_len": round(armhole_len, 1),
        "sleeve_cap_len": round(cap_len, 1),
        "sleeve_cap_height": round(cap_h, 1),
        "neck_opening": neck_opening,
        **extra,
    }
    return {"pieces": [front, back, sleeve], "checks": checks, "warnings": warnings}
