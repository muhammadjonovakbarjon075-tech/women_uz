"""BO'LAKLARNI MATO ENIGA JOYLASHTIRISH VA MATO SARFI.

Usul (oddiy va tushunarli):
1. Mato odatda uzunasiga ikki buklanadi: ishchi kenglik = mato eni / 2.
   Shunda juft bo'laklar (2 dona) bir marta kesilganda ikkalasi chiqadi,
   «buklamaga» deb belgilangan bo'laklar esa buklama chizig'iga qo'yiladi.
   Buklamasiz (bir qavat) usulda buklamali bo'lak to'liq (ikki yarim) holda, juft bo'lak ikki marta qo'yiladi.
2. Ikki usul sinab ko'riladi va qisqasi tanlanadi:
   a) «Quti» usuli: har bir bo'lak tikuv zaxirasi bilan to'g'ri to'rtburchak deb olinadi.
   b) «Shakl bo'yicha» usuli (professional bichuvchilar kabi): bo'lakning haqiqiy egri konturi 0,5 sm li
      ustunlarga bo'linadi va bo'laklar bir-biriga «kiydiriladi» — masalan, A-siluet bo'lakning keng etagi
      boshqa bo'lakning tor yelkasi yonida turadi. Bu ko'p hollarda matoni sezilarli tejaydi.
3. Ip yo'nalishi doim saqlanadi: bo'laklar faqat tik turadi. Oddiy matoda bo'lak 180° (teskari) qo'yilishi mumkin —
   ip yo'nalishi o'zgarmaydi. «Yo'nalishli mato» (gul, tuk, bir tomonga qaragan naqsh) tanlansa, hamma bo'lak bir
   tomonga qaraydi. Faqat «ko'ndalang kesish mumkin» deb belgilangan bo'laklar (belbog') 90° burilishi mumkin.
4. «Pastki chap» usuli: har bir bo'lak eng past bo'sh joyga qo'yiladi; bir necha tartib sinab ko'riladi
   va eng qisqa natija tanlanadi.
5. Mato uzunligi = eng pastdagi bo'lak oxiri + 10 sm (mato chetini tekislash uchun), 5 sm gacha yaxlitlanadi.
6. Isrof foizi = 1 − (bo'laklar yuzasi) / (ishlatilgan mato yuzasi).
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

import numpy as np

from .geometry import Piece, area, bbox

GAP = 1.0          # bo'laklar orasidagi masofa, sm
END_ALLOW = 10.0   # mato boshi va oxirini tekislash uchun, sm
RES = 0.5          # «shakl bo'yicha» joylashtirish ustuni kengligi, sm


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
    flipped: bool = False         # 180° teskari qo'yilgan (ip yo'nalishi o'zgarmaydi)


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


def _profile(outline, w):
    """Konturning har bir RES-ustunidagi eng yuqori va eng pastki nuqtasi (ustun ichidagi bo'shliqlar to'ldiriladi)."""
    n = max(1, math.ceil(w / RES - 1e-9))
    top = np.full(n, np.inf)
    bottom = np.full(n, -np.inf)
    pts = outline + outline[:1]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        lo, hi = min(x1, x2), max(x1, x2)
        c0, c1 = max(0, int(lo // RES)), min(n - 1, int(hi // RES))
        for c in range(c0, c1 + 1):
            a, b = max(lo, c * RES), min(hi, (c + 1) * RES)  # qirraning shu ustunga tushgan qismi
            if b < a:
                continue
            for xx in (a, b):
                yy = y1 if x2 == x1 else y1 + (xx - x1) * (y2 - y1) / (x2 - x1)
                if x2 == x1:
                    top[c], bottom[c] = min(top[c], y1, y2), max(bottom[c], y1, y2)
                else:
                    top[c], bottom[c] = min(top[c], yy), max(bottom[c], yy)
    filled = np.isfinite(top)
    if not filled.all():  # juda ingichka ustunlar: qo'shnisidan olamiz
        idx = np.where(filled)[0]
        for c in np.where(~filled)[0]:
            j = idx[np.argmin(np.abs(idx - c))]
            top[c], bottom[c] = top[j], bottom[j]
    return top, bottom


def _dilate(top, bottom, cells):
    """Bo'laklar orasida GAP qolishi uchun profilni chap-o'ngga kengaytiradi."""
    n = len(top)
    t = np.full(n + 2 * cells, np.inf)
    b = np.full(n + 2 * cells, -np.inf)
    for k in range(2 * cells + 1):
        t[k:k + n] = np.minimum(t[k:k + n], top)
        b[k:k + n] = np.maximum(b[k:k + n], bottom)
    return t, b


def _orientations(it, directional):
    w, h, out = it["w"], it["h"], it["outline"]
    res = [(out, w, h, False, False)]
    if not directional:
        if it["fold"]:   # buklama chizig'i x=0 da qolishi kerak: faqat tepa-past almashtiriladi
            res.append(([(x, h - y) for x, y in out], w, h, False, True))
        else:            # 180° burish: chap-o'ng juftlik ham, ip yo'nalishi ham saqlanadi
            res.append(([(w - x, h - y) for x, y in out], w, h, False, True))
    if it.get("alt"):
        ro, rw, rh = it["alt"]
        res.append((ro, rw, rh, True, False))
        if not directional:
            res.append(([(rw - x, rh - y) for x, y in ro], rw, rh, True, True))
    return res


def _shape_place(items, width, directional, cache):
    """«Shakl bo'yicha» pastki-chap joylashtirish (ustunli profillar bilan)."""
    ncols = int(width // RES + 1e-9)
    g = math.ceil(GAP / RES)
    depth = np.zeros(ncols)
    placed = []
    for it in items:
        key = id(it)
        if key not in cache:  # profillar har bir bo'lak uchun bir marta hisoblanadi
            cache[key] = []
            for outline, w, h, rot, flip in _orientations(it, directional):
                if w <= width + 1e-6:
                    cache[key].append((outline, w, h, rot, flip, *_dilate(*_profile(outline, w), g)))
        best = None
        for outline, w, h, rot, flip, t, b in cache[key]:
            n = len(t) - 2 * g
            last = 0 if it["fold"] else ncols - n
            if last < 0:
                continue
            # chuqurlik massivini chetlardan -inf bilan to'ldiramiz: bo'lak tashqarisidagi ustunlar to'sqinlik qilmaydi
            pad = np.concatenate([np.full(g, -np.inf), depth, np.full(g, -np.inf)])
            windows = np.lib.stride_tricks.sliding_window_view(pad, len(t))[: last + 1]
            need = np.maximum((windows - t).max(axis=1), 0.0)
            score = need + h
            xs = np.arange(last + 1)
            i = int(np.lexsort((xs, need, score))[0])
            cand = (score[i], need[i], i, outline, w, h, rot, flip, t, b)
            if best is None or cand[:3] < best[:3]:
                best = cand
        if best is None:
            raise LayoutError(it["piece"].name)
        _, y, xc, outline, w, h, rot, flip, t, b = best
        for k in range(len(t)):
            c = xc + k - g
            if 0 <= c < ncols and np.isfinite(b[k]):
                depth[c] = max(depth[c], y + b[k] + GAP)
        placed.append(({**it, "outline": outline, "w": w, "h": h, "rotated": rot, "flipped": flip}, xc * RES, float(y)))
    return placed


def _orders(items):
    keys = [lambda i: -i["h"], lambda i: -i["w"], lambda i: -(i["w"] * i["h"])]
    orders = []
    for k in keys:
        orders.append(sorted(items, key=lambda i, k=k: (not i["fold"], k(i))))  # buklamalilar avval
        orders.append(sorted(items, key=k))                                   # erkin tartib
        orders.append(sorted(items, key=lambda i, k=k: (i["fold"], k(i))))      # buklamalilar oxirida
    if len(items) <= 4:  # bo'lak kam bo'lsa, barcha tartiblarni sinaymiz
        orders += [list(p) for p in itertools.permutations(items)]
    return orders


def layout(pieces: list[Piece], *, fabric_width: float, folded: bool = True, seam: float = 1.0, hem: float = 3.0,
           directional: bool = False, shapes: bool = True) -> dict:
    usable = fabric_width / 2 if folded else fabric_width
    items = _items(pieces, seam, hem, folded)
    best, cache = None, {}
    for order in _orders(items):
        attempts = [_skyline_place(order, usable)]
        if shapes:
            attempts.append(_shape_place(order, usable, directional, cache))
        for placed in attempts:
            length = max(y + it["h"] for it, x, y in placed)
            if best is None or length < best[0] - 1e-6:
                best = (length, placed)
    length, placed = best
    result = []
    piece_area = 0.0
    for it, x, y in placed:
        outline = [(px + x, py + y) for px, py in it["outline"]]
        result.append(Placed(it["piece"], outline, x, y, it["w"], it["h"], it["mirrored"], it["full"], it.get("rotated", False),
                             it.get("flipped", False)))
        piece_area += area(it["outline"]) * (2 if folded else 1)
    fabric_len = math.ceil((length + END_ALLOW) / 5) * 5
    used_area = fabric_width * fabric_len
    waste = max(0.0, 1 - piece_area / used_area)
    return {
        "placed": result, "usable_width": usable, "fabric_width": fabric_width, "folded": folded,
        "length_cm": fabric_len, "length_m": fabric_len / 100, "waste_pct": round(waste * 100, 1),
        "pieces_area_cm2": round(piece_area), "directional": directional,
    }


def best_for_widths(pieces: list[Piece], widths, *, seam=1.0, hem=3.0, directional=False) -> list[dict]:
    """Har bir mato eni uchun eng yaxshi natija (buklangan yoki bir qavat — qaysi biri qisqa bo'lsa)."""
    rows = []
    for w in widths:
        options = []
        for folded in (True, False):
            try:
                options.append(layout(pieces, fabric_width=w, folded=folded, seam=seam, hem=hem, directional=directional))
            except LayoutError:
                continue
        if not options:
            rows.append({"fabric_width": w, "ok": False})
            continue
        best = min(options, key=lambda r: (r["length_cm"], not r["folded"]))
        rows.append({"fabric_width": w, "ok": True, "length_m": best["length_m"], "waste_pct": best["waste_pct"],
                     "folded": best["folded"]})
    return rows
