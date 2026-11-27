"""BO'LAKLARNI MATO ENIGA JOYLASHTIRISH VA MATO SARFI.

Usul (oddiy va tushunarli):
1. Mato odatda uzunasiga ikki buklanadi: ishchi kenglik = mato eni / 2.
   Shunda juft bo'laklar (2 dona) bir marta kesilganda ikkalasi chiqadi,
   «buklamaga» deb belgilangan bo'laklar esa buklama chizig'iga qo'yiladi.
   Buklamasiz (bir qavat) usulda buklamali bo'lak to'liq (ikki yarim) holda, juft bo'lak ikki marta qo'yiladi.
2. Har bir bo'lak tikuv zaxirasi bilan birga to'g'ri to'rtburchak «quti» deb olinadi.
   (Bu haqiqiy egri chiziqli zich joylashtirish — nesting emas; haqiqiy sarf biroz kamroq bo'lishi mumkin.)
3. Bo'laklar ip yo'nalishida — tik holda qo'yiladi va hammasi bir tomonga qaraydi, shuning uchun gulli va
   tukli (yo'nalishli) matolar uchun ham to'g'ri. Faqat «ko'ndalang kesish mumkin» deb belgilangan bo'laklar
   (belbog') 90° burilishi mumkin.
4. «Pastki chap» usuli: har bir bo'lak eng past bo'sh joyga qo'yiladi; bir necha tartib sinab ko'riladi
   va eng qisqa natija tanlanadi.
5. Mato uzunligi = eng pastdagi bo'lak oxiri + 10 sm (mato chetini tekislash uchun), 5 sm gacha yaxlitlanadi.
6. Isrof foizi = 1 − (bo'laklar yuzasi) / (ishlatilgan mato yuzasi).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .geometry import Piece, area, bbox

GAP = 1.0          # bo'laklar orasidagi masofa, sm
END_ALLOW = 10.0   # mato boshi va oxirini tekislash uchun, sm


@dataclass
class Placed:
    piece: Piece
    outline: list            # kesish konturi (zaxira bilan), matoga joylangan koordinatalarda
    x: float
    y: float
    w: float
    h: float
    mirrored: bool = False
    full_from_fold: bool = False  # buklamasiz usulda: buklamali bo'lak ochilgan holda
    rotated: bool = False         # ko'ndalang ip bo'yicha (90°) qo'yilgan


class LayoutError(ValueError):
    pass


def _rotated(outline, w, h):
    return [(h - y, x) for x, y in outline], h, w


def _items(pieces: list[Piece], seam: float, hem: float, folded: bool):
    """Joylashtiriladigan qutilar ro'yxati."""
    items = []
    for p in pieces:
        cut = p.cut_outline(seam, hem)
        x0, y0, x1, y1 = bbox(cut)
        norm = [(x - x0, y - y0) for x, y in cut]
        w, h = x1 - x0, y1 - y0
        if folded:
            # buklangan matoda: juft bo'lak bir marta qo'yiladi, buklamali bo'lak buklamaga
            items.append({"piece": p, "outline": norm, "w": w, "h": h, "fold": p.on_fold, "mirrored": False, "full": False})
        else:
            if p.on_fold:
                # ochilgan bo'lak: chap yarmi ko'zgu nusxa + o'ng yarmi
                full = [(w - x, y) for x, y in norm] + [(w + x, y) for x, y in reversed(norm)]
                items.append({"piece": p, "outline": full, "w": 2 * w, "h": h, "fold": False, "mirrored": False, "full": True})
            else:
                for i in range(p.qty):
                    out = norm if i == 0 else [(w - x, y) for x, y in norm]
                    items.append({"piece": p, "outline": out, "w": w, "h": h, "fold": False, "mirrored": i == 1, "full": False})
    for it in items:
        it["alt"] = _rotated(it["outline"], it["w"], it["h"]) if it["piece"].rotatable and not it["fold"] else None
    return items


def _skyline_place(items, width):
    """Pastki-chap joylashtirish. Buklamali qutilar x=0 (buklama chizig'i) ga qo'yiladi."""
    placed = []
    skyline = [(0.0, width, 0.0)]  # (x, w, y) segmentlar

    def fit_y(x, w):
        y = 0.0
        for sx, sw, sy in skyline:
            if sx + sw <= x or sx >= x + w:
                continue
            y = max(y, sy)
        return y

    def add_to_skyline(x, w, top):
        nonlocal skyline
        new = []
        for sx, sw, sy in skyline:
            left_end, right_start = x, x + w
            if sx + sw <= left_end or sx >= right_start:
                new.append((sx, sw, sy))
                continue
            if sx < left_end:
                new.append((sx, left_end - sx, sy))
            if sx + sw > right_start:
                new.append((right_start, sx + sw - right_start, sy))
        new.append((x, w, top))
        new.sort()
        # qo'shni bir xil balandlikdagi segmentlarni birlashtiramiz
        merged = []
        for seg in new:
            if merged and abs(merged[-1][2] - seg[2]) < 1e-6 and abs(merged[-1][0] + merged[-1][1] - seg[0]) < 1e-6:
                merged[-1] = (merged[-1][0], merged[-1][1] + seg[1], seg[2])
            else:
                merged.append(seg)
        skyline = merged

    for it in items:
        orientations = [(it["outline"], it["w"], it["h"], False)]
        if it.get("alt"):
            orientations.append((*it["alt"], True))
        best = None
        for outline, iw, ih, rot in orientations:
            w = iw + GAP
            if iw > width + 1e-6:
                continue
            if it["fold"]:
                candidates = [0.0]
            else:
                candidates = sorted({sx for sx, _, _ in skyline} | {max(0.0, sx + sw - w) for sx, sw, _ in skyline})
            for x in candidates:
                if x + iw > width + 1e-6:
                    continue
                y = fit_y(x, min(w, width - x))
                key = (y + ih, y, x)  # pastki chekkasi eng yuqori bo'lgan joy afzal
                if best is None or key < best[0]:
                    best = (key, x, y, outline, iw, ih, rot)
        if best is None:
            raise LayoutError(it["piece"].name)
        _, x, y, outline, iw, ih, rot = best
        add_to_skyline(x, min(iw + GAP, width - x), y + ih + GAP)
        placed.append(({**it, "outline": outline, "w": iw, "h": ih, "rotated": rot}, x, y))
    return placed


def layout(pieces: list[Piece], *, fabric_width: float, folded: bool = True, seam: float = 1.0, hem: float = 3.0) -> dict:
    usable = fabric_width / 2 if folded else fabric_width
    items = _items(pieces, seam, hem, folded)
    keys = [lambda i: -i["h"], lambda i: -i["w"], lambda i: -(i["w"] * i["h"])]
    orders = []
    for k in keys:
        orders.append(sorted(items, key=lambda i, k=k: (not i["fold"], k(i))))  # buklamalilar avval
        orders.append(sorted(items, key=k))                                   # erkin tartib
        orders.append(sorted(items, key=lambda i, k=k: (i["fold"], k(i))))      # buklamalilar oxirida
    best = None
    for order in orders:
        placed = _skyline_place(order, usable)
        length = max(y + it["h"] for it, x, y in placed)
        if best is None or length < best[0]:
            best = (length, placed)
    length, placed = best
    result = []
    piece_area = 0.0
    for it, x, y in placed:
        outline = [(px + x, py + y) for px, py in it["outline"]]
        result.append(Placed(it["piece"], outline, x, y, it["w"], it["h"], it["mirrored"], it["full"], it.get("rotated", False)))
        piece_area += area(it["outline"]) * (2 if folded else 1)
    fabric_len = math.ceil((length + END_ALLOW) / 5) * 5
    used_area = fabric_width * fabric_len
    waste = max(0.0, 1 - piece_area / used_area)
    return {
        "placed": result, "usable_width": usable, "fabric_width": fabric_width, "folded": folded,
        "length_cm": fabric_len, "length_m": fabric_len / 100, "waste_pct": round(waste * 100, 1),
        "pieces_area_cm2": round(piece_area),
    }


def best_for_widths(pieces: list[Piece], widths, *, seam=1.0, hem=3.0) -> list[dict]:
    """Har bir mato eni uchun eng yaxshi natija (buklangan yoki bir qavat — qaysi biri qisqa bo'lsa)."""
    rows = []
    for w in widths:
        options = []
        for folded in (True, False):
            try:
                options.append(layout(pieces, fabric_width=w, folded=folded, seam=seam, hem=hem))
            except LayoutError:
                continue
        if not options:
            rows.append({"fabric_width": w, "ok": False})
            continue
        best = min(options, key=lambda r: (r["length_cm"], not r["folded"]))
        rows.append({"fabric_width": w, "ok": True, "length_m": best["length_m"], "waste_pct": best["waste_pct"],
                     "folded": best["folded"]})
    return rows
