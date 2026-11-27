"""Simple sewing projects made of rectangles: home textiles and beginner patterns.

Every project turns a few measurements (cm) into a list of rectangular pieces (cut sizes already include
seam and hem allowances). `fabric_layout` places the pieces on a fabric of the given width with a simple
shelf packing and reports the fabric length to buy. Results are estimates: the page says so.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    key: str
    label: str
    hint: str
    lo: float
    hi: float
    default: float
    step: str = "1"


@dataclass(frozen=True)
class Cut:
    name: str
    w: float  # cm, with allowances
    h: float
    count: int = 1
    # "w": if the piece is wider than the fabric, join it from vertical strips (curtains: seams must run
    # top to bottom). "auto": split the shorter side.
    split: str = "auto"


SEAM = 1.0  # cm, seam allowance used when a piece has to be joined from strips

HOME_WIDTHS = (110, 140, 150, 160, 220, 240, 280, 300)


# ---------------------------------------------------------------- home textiles

def _curtain(v):
    panels = int(v["panels"])
    panel_w = v["rod"] * v["fullness"] / panels + 6  # 1.5 + 1.5 cm double side hems on both sides
    drop = v["height"] + 5 + 10  # top tape hem 5 cm, double bottom hem 10 cm
    return [Cut("Parda bo'lagi", round(panel_w), round(drop), panels, split="w")]


def _pillow(v):
    # envelope pillowcase from one strip: front + back + 20 cm flap + two 2.5 cm hems
    return [Cut("Yostiq jildi (konvert usuli)", v["width"] + 2, 2 * v["length"] + 25, int(v["count"]))]


def _sheet(v):
    tuck = 2 * v["depth"] + 2 * 15 + 2 * 3  # sides of the mattress + 15 cm tucked under + 3 cm hems
    return [Cut("Choyshab", v["width"] + tuck, v["length"] + tuck)]


def _duvet(v):
    return [Cut("Ko'rpa jildi tomoni", v["width"] + 3, v["length"] + 7, 2 * int(v["count"]))]


def _tablecloth(v):
    d = 2 * v["drop"] + 4  # overhang on both sides + 2 cm hems
    return [Cut("Dasturxon", v["length"] + d, v["width"] + d)]


HOME_ITEMS = {
    "parda": {
        "name": "Parda (shtora, tyul)",
        "desc": "Karniz uzunligi va balandlikni yozing: qancha mato kerakligi va bo'laklar chiqadi.",
        "fields": [
            Field("rod", "Karniz uzunligi", "Parda osiladigan qismning uzunligi", 40, 800, 200),
            Field("height", "Parda uzunligi", "Karnizdan polgacha (yoki deraza tokchasigacha)", 40, 350, 250),
            Field("fullness", "Burma koeffitsienti", "1.5 — kam burma, 2 — o'rtacha, 2.5 — juda burmali", 1, 3, 2, "0.5"),
            Field("panels", "Necha qism", "1 — bitta parda, 2 — o'rtadan ochiladigan ikki qism", 1, 2, 2),
        ],
        "width": 280,
        "cuts": _curtain,
        "tips": [
            "Tyul va ko'p pardabop matolar 280–300 sm enli bo'ladi: unda mato bo'yi parda uzunligiga ketadi va choksiz chiqadi.",
            "Yuqori qismga shtora lentasi tikiladi: lenta uzunligi parda eniga teng, ozroq zaxira bilan oling.",
            "Gulli matoda naqsh pastga qarab ketmasligini tekshiring.",
        ],
        "tools": ["Shtora lentasi (parda eniga teng)", "Karniz ilgaklari", "Ip", "Dazmol", "Santimetr lenta"],
        "steps": [
            "Matoni yuving yoki bug'li dazmol bilan dazmollang (kirishmasligi uchun).",
            "Bo'laklarni jadvaldagi o'lchamda kesing.",
            "Yon tomonlarini 1.5 sm + 1.5 sm ikki marta bukib tiking.",
            "Yuqorisiga shtora lentasini qo'yib, 5 sm bukib tiking.",
            "Pardani osib ko'ring, keyin pastini kerakli uzunlikda 5 + 5 sm bukib tiking.",
            "Lenta iplarini tortib burmani tekislang va osing.",
        ],
    },
    "yostiq": {
        "name": "Yostiq jildi",
        "desc": "Konvert usulida, tugma va zamoksiz. Eng oson buyumlardan biri.",
        "fields": [
            Field("width", "Yostiq eni", "Masalan 50 yoki 70", 20, 100, 50),
            Field("length", "Yostiq bo'yi", "Masalan 70", 20, 100, 70),
            Field("count", "Nechta", "", 1, 10, 2),
        ],
        "width": 150,
        "cuts": _pillow,
        "tips": ["Paxta (bo'z, satin, poplin) eng qulay mato.", "Bitta matodan choyshab va yostiq jildini birga hisoblab oling."],
        "tools": ["Ip", "To'g'nag'ichlar", "Dazmol", "Bo'r"],
        "steps": [
            "Bo'lakni kesing. Ikkala qisqa tomonini 1 + 1.5 sm bukib tiking.",
            "Bo'lakni yuzi ichkariga qilib buklang: bir uchi yostiq bo'yiga teng, ikkinchi uchi 20 sm ustiga chiqib turadi (konvert).",
            "Yon tomonlarini 1 sm qoldirib tiking, chetlarini yo'rmang.",
            "Ag'darib, burchaklarini chiqaring va dazmollang.",
        ],
    },
    "choyshab": {
        "name": "Choyshab",
        "desc": "To'shak o'lchamini yozing: to'shak ostiga qayriladigan zaxira bilan hisoblanadi.",
        "fields": [
            Field("width", "To'shak eni", "Masalan 90, 140, 160", 60, 220, 160),
            Field("length", "To'shak bo'yi", "Odatda 190–200", 150, 220, 200),
            Field("depth", "To'shak qalinligi", "Odatda 15–25", 5, 40, 20),
        ],
        "width": 220,
        "cuts": _sheet,
        "tips": ["Choyshabbop bo'z 220 va 240 sm enli bo'ladi: choksiz chiqadi.",
                 "Ensiz matoda choyshab ikki bo'lakdan ulanadi: chok o'rtada emas, chetroqda bo'lsa qulayroq."],
        "tools": ["Ip", "Dazmol", "Santimetr lenta"],
        "steps": [
            "Matoni yuvib, quritib, dazmollang.",
            "Kerak bo'lsa, bo'laklarni uzun tomonidan ulab tiking va chokni yo'rmang.",
            "To'rt tomonini 1 + 2 sm bukib tiking.",
        ],
    },
    "korpa-jildi": {
        "name": "Ko'rpa jildi (pododeyalnik)",
        "desc": "Ko'rpa o'lchamini yozing: ikki tomoni va ochiladigan joyi bilan hisoblanadi.",
        "fields": [
            Field("width", "Ko'rpa eni", "Masalan 140, 160, 200", 80, 240, 160),
            Field("length", "Ko'rpa bo'yi", "Masalan 205, 215", 100, 240, 215),
            Field("count", "Nechta", "", 1, 4, 1),
        ],
        "width": 220,
        "cuts": _duvet,
        "tips": ["Ochiladigan joyni pastki tomonda 50–60 sm qoldiring yoki tugma, zamok qo'ying."],
        "tools": ["Ip", "Tugmalar yoki zamok (ixtiyoriy)", "Dazmol"],
        "steps": [
            "Ikki bo'lakni kesing, ochiladigan tomonini 1 + 2.5 sm bukib tiking.",
            "Bo'laklarni yuzma-yuz qo'yib, uch tomonini 1.5 sm qoldirib tiking.",
            "Ochiladigan tomonning ikki chetini 30–40 sm tikib, o'rtasini ochiq qoldiring.",
            "Ag'darib, burchaklarini chiqaring, dazmollang.",
        ],
    },
    "dasturxon": {
        "name": "Dasturxon",
        "desc": "Stol o'lchamini va qancha osilib turishini yozing.",
        "fields": [
            Field("length", "Stol uzunligi", "Dumaloq stol uchun diametrni yozing", 40, 400, 150),
            Field("width", "Stol eni", "Dumaloq stol uchun diametrni yozing", 40, 200, 90),
            Field("drop", "Osilib turishi", "Stol chetidan pastga, odatda 20–30", 0, 60, 25),
        ],
        "width": 150,
        "cuts": _tablecloth,
        "tips": ["Dumaloq dasturxon uchun kvadrat kesib, burchaklarini dumaloq qilib qirqing.",
                 "Dog' tushmaydigan (teflon qoplamali) mato oshxona uchun qulay."],
        "tools": ["Ip", "Dazmol", "Bo'r"],
        "steps": [
            "Bo'lakni kesing (dumaloq bo'lsa, ip va bo'r bilan doira chizing).",
            "Chetlarini 1 + 1 sm bukib tiking. Burchaklarni chiroyli bukish uchun avval dazmollang.",
        ],
    },
}


# ---------------------------------------------------------------- beginner patterns

def _apron(v):
    w, length = v["width"], v["length"]
    return [
        Cut("Fartuk asosi", w + 4, length + 6),
        Cut("Bo'yin bog'ichi", 8, 60),
        Cut("Bel bog'ichi", 8, 80, 2),
        Cut("Cho'ntak", 22, 20),
    ]


def _tote(v):
    w, h, d = v["width"], v["height"], v["depth"]
    main = Cut("Sumka asosi (bitta bo'lak, tagi buklanadi)", w + d + 2, 2 * h + d + 6)
    return [main, Cut("Astar (ixtiyoriy)", main.w, main.h), Cut("Dasta", 10, 60, 2)]


def _kids_skirt(v):
    waist, length = v["waist"], v["length"]
    return [Cut("Yubka bo'lagi", round(waist * 2 + 2), length + 4 + 3)]


PATTERNS = {
    "fartuk": {
        "name": "Fartuk (oshxona uchun)",
        "desc": "To'rtburchak bo'laklardan, cho'ntakli va bog'ichli.",
        "fields": [
            Field("width", "Fartuk eni", "Bir yonboshdan ikkinchisigacha, odatda 55–65", 40, 90, 60),
            Field("length", "Fartuk uzunligi", "Ko'krak tepasidan tizzagacha, odatda 80–90", 50, 110, 85),
        ],
        "width": 150,
        "cuts": _apron,
        "tips": ["Qalinroq paxta yoki zig'ir mato yaxshi. Yuviladigan bo'lsin."],
        "tools": ["Ip", "To'g'nag'ichlar", "Bo'r", "Dazmol"],
        "steps": [
            "Asos bo'lagining yuqori ikki burchagidan qo'ltiq o'yig'ini chizing: tepadan 20 sm pastga, yondan 12 sm ichkariga, yoy qilib kesing.",
            "Bog'ichlarni uzunasiga buklab, uchini va bir yonini tikib ag'daring, dazmollang.",
            "Asos chetlarini 1 + 1 sm bukib tiking, qo'ltiq o'yiqlarini ham.",
            "Bo'yin bog'ichini tepaga, bel bog'ichlarini o'yiq tugagan joyga tiking.",
            "Cho'ntak chetlarini bukib, fartukning o'rtasiga uch tomonidan tiking.",
        ],
    },
    "sumka": {
        "name": "Xalta-sumka (shopper)",
        "desc": "Bozor va do'kon uchun mustahkam sumka, tagi kengaytirilgan.",
        "fields": [
            Field("width", "Sumka eni", "Masalan 38", 20, 60, 38),
            Field("height", "Sumka balandligi", "Masalan 40", 20, 60, 40),
            Field("depth", "Tagining kengligi", "0 — yassi sumka, 8–12 — keng tag", 0, 20, 10),
        ],
        "width": 150,
        "cuts": _tote,
        "tips": ["Brezent, denim yoki qalin paxta mos keladi.", "Astar qo'shsangiz, sumka chiroyliroq va mustahkamroq bo'ladi."],
        "tools": ["Qalin ip", "Jinsi ignasi (qalin mato uchun)", "To'g'nag'ichlar", "Dazmol"],
        "steps": [
            "Asos bo'lagini eniga buklang (yuzi ichkariga), ikki yonini 1 sm qoldirib tiking.",
            "Tagini kengaytirish uchun pastki burchaklarni uchburchak qilib yassilang va tag kengligi bo'yicha ko'ndalang tiking.",
            "Dastalarni uzunasiga 4 qavat qilib buklab, ikki chetidan tiking.",
            "Sumka og'zini 1 + 2 sm bukib, dastalarni orasiga qo'yib tiking. Dastalarni X shaklida yana bir bor mustahkamlang.",
        ],
    },
    "bolalar-yubkasi": {
        "name": "Bolalar yubkasi (rezinkali)",
        "desc": "Bitta to'rtburchakdan, belida rezinka. 1 soatda tayyor bo'ladi.",
        "fields": [
            Field("waist", "Bel aylanasi", "Bolaning beli, masalan 50", 35, 80, 52),
            Field("length", "Yubka uzunligi", "Beldan istalgan joygacha", 15, 70, 30),
        ],
        "width": 150,
        "cuts": _kids_skirt,
        "tips": ["Rezinka uzunligi: bel aylanasidan 3–5 sm kam, 2–3 sm enli.", "Paxta, shtapel yoki yengil trikotaj mos."],
        "tools": ["Rezinka (2–3 sm enli)", "Bulavka (rezinka o'tkazish uchun)", "Ip", "Dazmol"],
        "steps": [
            "Bo'lakni yuzi ichkariga qilib buklang va qisqa tomonidan tikib, halqa qiling.",
            "Tepasini 1 + 3 sm bukib tiking, rezinka o'tkazish uchun 3 sm teshik qoldiring.",
            "Bulavka bilan rezinkani o'tkazing, uchlarini ustma-ust qo'yib mahkam tiking, teshikni yoping.",
            "Pastini 1 + 2 sm bukib tiking.",
        ],
    },
}


# ---------------------------------------------------------------- parsing and layout

def parse(fields: list[Field], args) -> tuple[dict[str, float], dict[str, str]]:
    """Read numbers from the query string. Returns (values, errors); errors map key -> "lo–hi"."""
    values, errors = {}, {}
    for f in fields:
        raw = (args.get(f.key) or "").strip().replace(",", ".")
        try:
            num = float(raw)
            if not math.isfinite(num):
                raise ValueError
        except ValueError:
            errors[f.key] = f"{f.lo:g}–{f.hi:g}"
            continue
        if not (f.lo <= num <= f.hi):
            errors[f.key] = f"{f.lo:g}–{f.hi:g}"
        values[f.key] = num
    return values, errors


def _split(cut: Cut, fabric_width: float) -> tuple[Cut, int]:
    """A piece wider than the fabric in both directions is joined from k strips (1 cm seam each side)."""
    if cut.split == "w":
        side, other = cut.w, cut.h
    else:
        side, other = min(cut.w, cut.h), max(cut.w, cut.h)
    k = 2
    while (side + 2 * SEAM * (k - 1)) / k > fabric_width:
        k += 1
    strip = math.ceil((side + 2 * SEAM * (k - 1)) / k)
    return Cut(cut.name, strip, other, cut.count * k), k


def fabric_layout(cuts: list[Cut], fabric_width: float) -> dict:
    """Shelf packing across the fabric width. Returns pieces, placements and fabric length (cm)."""
    pieces, joins = [], []
    for c in cuts:
        if min(c.w, c.h) > fabric_width:
            c2, k = _split(c, fabric_width)
            joins.append((c.name, k))
            pieces.append(c2)
        else:
            pieces.append(c)
    items = []
    for c in pieces:
        for _ in range(c.count):
            items.append(c)
    # biggest first; orient each piece so the side that fits goes across the fabric, preferring the long side across
    items.sort(key=lambda c: -max(c.w, c.h))
    placements, shelves = [], []  # shelf: [y, height, used_x]
    length = 0.0
    for c in items:
        options = [(c.w, c.h), (c.h, c.w)]
        options = [o for o in options if o[0] <= fabric_width] or [options[0]]
        placed = False
        for shelf in shelves:
            for across, along in options:
                if shelf[2] + across <= fabric_width and along <= shelf[1]:
                    placements.append((c.name, shelf[2], shelf[0], across, along))
                    shelf[2] += across
                    placed = True
                    break
            if placed:
                break
        if not placed:
            across, along = max(options, key=lambda o: o[0])
            shelves.append([length, along, across])
            placements.append((c.name, 0.0, length, across, along))
            length += along
    length = math.ceil(length / 5) * 5
    return {
        "pieces": pieces,
        "joins": joins,
        "placements": placements,
        "length": length,
        "meters": math.ceil(length / 10) / 10,
        "meters_extra": math.ceil(length * 1.1 / 10) / 10,
        "width": fabric_width,
    }


def layout_svg(result: dict) -> str:
    """Fabric drawn horizontally: x = fabric length, y = fabric width. Pieces are numbered."""
    L, W = max(result["length"], 1), result["width"]
    names = list(dict.fromkeys(p[0] for p in result["placements"]))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -14 {L + 8:.0f} {W + 22:.0f}" '
             f'class="simple-layout-svg" role="img" aria-label="Matoga joylashtirish">',
             f'<rect x="0" y="0" width="{L:.0f}" height="{W:.0f}" class="fabric-rect"/>']
    for name, x_across, y_along, across, along in result["placements"]:
        n = names.index(name) + 1
        x, y, w, h = y_along, x_across, along, across
        parts.append(f'<rect x="{x + 0.6:.1f}" y="{y + 0.6:.1f}" width="{max(w - 1.2, 1):.1f}" '
                     f'height="{max(h - 1.2, 1):.1f}" class="piece-rect piece-rect--{(n - 1) % 4}"/>')
        size = max(6, min(w, h) / 3)
        parts.append(f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + size / 3:.1f}" font-size="{size:.0f}" '
                     f'text-anchor="middle" class="piece-num">{n}</text>')
    fs = max(6, W / 14)
    parts.append(f'<text x="{L / 2:.0f}" y="-4" font-size="{fs:.0f}" text-anchor="middle" class="dim">{L:.0f} sm</text>')
    parts.append("</svg>")
    return "".join(parts)
