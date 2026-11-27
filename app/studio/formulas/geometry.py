"""Andoza geometriyasi uchun yordamchi funksiyalar (birlik: santimetr).

Koordinatalar: x — o'ngga, y — pastga (qog'ozdagi kabi). Bo'lak konturi nuqtalar ro'yxati,
har bir nuqtadan keyingi nuqtagacha bo'lgan qirraning turi bor:
  "seam" — oddiy chok (tikuv zaxirasi qo'shiladi),
  "hem"  — etak (kattaroq zaxira),
  "fold" — mato buklamasi (zaxira qo'shilmaydi, bu chiziq buklamaga qo'yiladi).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

Point = tuple[float, float]


def bezier(p0: Point, p1: Point, p2: Point, p3: Point | None = None, steps: int = 12) -> list[Point]:
    """Kvadratik (3 nuqta) yoki kubik (4 nuqta) Bezier egri chizig'i nuqtalari (p0 dan tashqari)."""
    out = []
    for i in range(1, steps + 1):
        t = i / steps
        if p3 is None:
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        else:
            x = ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0])
            y = ((1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1])
        out.append((x, y))
    return out


def polyline_length(points: list[Point]) -> float:
    return sum(math.dist(points[i], points[i + 1]) for i in range(len(points) - 1))


def area(points: list[Point]) -> float:
    """Ko'pburchak yuzasi (shoelace formulasi), musbat qiymat."""
    s = 0.0
    for i, (x1, y1) in enumerate(points):
        x2, y2 = points[(i + 1) % len(points)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def bbox(points: list[Point]) -> tuple[float, float, float, float]:
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def _signed_area(points: list[Point]) -> float:
    s = 0.0
    for i, (x1, y1) in enumerate(points):
        x2, y2 = points[(i + 1) % len(points)]
        s += x1 * y2 - x2 * y1
    return s / 2


def offset_polygon(points: list[Point], distances: list[float]) -> list[Point]:
    """Har bir qirrani o'z masofasiga tashqariga suradi (tikuv zaxirasi).

    distances[i] — points[i] dan points[i+1] gacha bo'lgan qirra uchun zaxira (sm).
    Qo'shni qirralar chiziqlarining kesishgan nuqtasi yangi burchak bo'ladi; deyarli parallel
    qirralarda (egri chiziq bo'laklari) o'rtacha nuqta olinadi; o'tkir burchakda «tikan» chiqmasligi
    uchun siljish chegaralanadi.
    """
    n = len(points)
    orient = 1 if _signed_area(points) > 0 else -1  # y pastga qaragan koordinatada yo'nalish
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = points[i], points[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy) or 1e-9
        # tashqi normal
        nx, ny = (dy / length, -dx / length) if orient > 0 else (-dy / length, dx / length)
        d = distances[i]
        lines.append(((x1 + nx * d, y1 + ny * d), (x2 + nx * d, y2 + ny * d), (nx, ny), d))
    out = []
    for i in range(n):
        a1, a2, na, da = lines[i - 1]
        b1, b2, nb, db = lines[i]
        # chiziqlar kesishmasi
        ax, ay = a2[0] - a1[0], a2[1] - a1[1]
        bx, by = b2[0] - b1[0], b2[1] - b1[1]
        denom = ax * by - ay * bx
        corner = points[i]
        if abs(denom) < 1e-9:
            out.append(((a2[0] + b1[0]) / 2, (a2[1] + b1[1]) / 2))
            continue
        t = ((b1[0] - a1[0]) * by - (b1[1] - a1[1]) * bx) / denom
        px, py = a1[0] + ax * t, a1[1] + ay * t
        limit = 3 * max(da, db, 0.1)
        if math.dist((px, py), corner) > limit:  # o'tkir burchak: tikanni kesamiz
            px = corner[0] + (na[0] + nb[0]) / 2 * max(da, db)
            py = corner[1] + (na[1] + nb[1]) / 2 * max(da, db)
        out.append((px, py))
    return out


@dataclass
class Piece:
    """Andoza bo'lagi."""

    key: str                       # ichki nom, masalan "front"
    name: str                      # ko'rinadigan nom, masalan "OLD BO'LAK"
    points: list[Point]            # chok chizig'i (zaxirasiz), yopiq kontur
    kinds: list[str]               # har bir qirraning turi: seam | hem | fold
    qty: int = 1                   # nechta kesiladi (2 = juft, ko'zgu nusxa)
    on_fold: bool = False          # buklamaga qo'yiladimi
    rotatable: bool = False        # ko'ndalang ip bo'yicha ham kesish mumkinmi (masalan, belbog')
    grain: tuple[Point, Point] | None = None  # ip yo'nalishi strelkasi
    marks: list[tuple[Point, Point]] = field(default_factory=list)  # vitochka va boshqa belgilar
    notes: list[str] = field(default_factory=list)

    def cut_outline(self, seam: float, hem: float) -> list[Point]:
        dist = {"seam": seam, "hem": hem, "fold": 0.0}
        return offset_polygon(self.points, [dist[k] for k in self.kinds])

    def seam_area(self) -> float:
        return area(self.points)
