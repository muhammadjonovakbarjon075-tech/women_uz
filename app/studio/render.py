"""Draw patterns and fabric layouts as SVG, and a 1:1 A4-tiled PDF for home printing."""
from __future__ import annotations

from fpdf import FPDF

from .formulas.geometry import Piece, bbox

PIECE_COLORS = ["#B3262E", "#2B3A67", "#8A5A12", "#2E6B3F", "#6B3FA0"]


def _path(points, close=True) -> str:
    d = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in points)
    return d + (" Z" if close else "")


def _arrow(p1, p2, color, cls="grain") -> str:
    (x1, y1), (x2, y2) = p1, p2
    return (f'<g class="{cls}"><line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="0.25"/>'
            f'<path d="M {x2 - 1:.2f} {y2 - 2:.2f} L {x2:.2f} {y2:.2f} L {x2 + 1:.2f} {y2 - 2:.2f}" fill="none" stroke="{color}" stroke-width="0.25"/>'
            f'<path d="M {x1 - 1:.2f} {y1 + 2:.2f} L {x1:.2f} {y1:.2f} L {x1 + 1:.2f} {y1 + 2:.2f}" fill="none" stroke="{color}" stroke-width="0.25"/></g>')


def piece_svg(piece: Piece, *, seam: float, hem: float, color: str, scale_label: str = "") -> str:
    """One pattern piece: cut line (solid), stitch line (dashed), labels, grain arrow, fold marking."""
    cut = piece.cut_outline(seam, hem)
    x0, y0, x1, y1 = bbox(cut)
    pad = 3
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    tx, ty = -x0 + pad, -y0 + pad
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" class="piece-svg" role="img" '
             f'aria-label="{piece.name}">',
             f'<g transform="translate({tx:.2f} {ty:.2f})">',
             f'<path d="{_path(cut)}" fill="{color}" fill-opacity="0.07" stroke="{color}" stroke-width="0.35"/>',
             f'<path d="{_path(piece.points)}" fill="none" stroke="{color}" stroke-width="0.2" stroke-dasharray="1 0.8"/>']
    # fold edge
    n = len(piece.points)
    for i, kind in enumerate(piece.kinds):
        if kind == "fold":
            a, b = piece.points[i], piece.points[(i + 1) % n]
            parts.append(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="{color}" stroke-width="0.6"/>')
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            parts.append(f'<text x="{mx + 1.2:.2f}" y="{my:.2f}" font-size="2" fill="{color}" transform="rotate(90 {mx + 1.2:.2f} {my:.2f})">BUKLAMA</text>')
    for a, b in piece.marks:
        parts.append(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="{color}" stroke-width="0.25"/>')
    if piece.grain:
        parts.append(_arrow(piece.grain[0], piece.grain[1], color))
    cx = (min(p[0] for p in piece.points) + max(p[0] for p in piece.points)) / 2
    cy = (min(p[1] for p in piece.points) + max(p[1] for p in piece.points)) / 2
    fs = max(2.0, min(4.0, (x1 - x0) / 8))
    parts.append(f'<text x="{cx:.2f}" y="{cy:.2f}" font-size="{fs:.2f}" text-anchor="middle" fill="{color}" font-weight="700">{piece.name}</text>')
    parts.append(f'<text x="{cx:.2f}" y="{cy + fs * 1.3:.2f}" font-size="{fs * 0.7:.2f}" text-anchor="middle" fill="{color}">× {piece.qty}{" · buklamaga" if piece.on_fold else ""}</text>')
    parts.append("</g></svg>")
    return "".join(parts)


def layout_svg(result: dict) -> str:
    W = result["usable_width"]
    L = result["length_cm"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -8 {W + 12:.1f} {L + 16:.1f}" class="layout-svg" role="img" '
             f'aria-label="Matoga joylashtirish">',
             f'<rect x="0" y="0" width="{W:.1f}" height="{L:.1f}" class="fabric-rect"/>']
    if result["folded"]:
        parts.append(f'<line x1="0" y1="0" x2="0" y2="{L:.1f}" class="fold-line"/>')
        parts.append(f'<text x="-2" y="{L / 2:.1f}" class="dim" transform="rotate(-90 -2 {L / 2:.1f})" text-anchor="middle">BUKLAMA</text>')
    names = {}
    for pl in result["placed"]:
        color = PIECE_COLORS[names.setdefault(pl.piece.key, len(names)) % len(PIECE_COLORS)]
        parts.append(f'<path d="{_path(pl.outline)}" fill="{color}" fill-opacity="0.15" stroke="{color}" stroke-width="0.4"/>')
        fs = max(2.0, min(4.5, pl.w / (len(pl.piece.name) * 0.62 + 1)))
        cx, cy = pl.x + pl.w / 2, pl.y + pl.h / 2
        parts.append(f'<text x="{cx:.1f}" y="{cy:.1f}" font-size="{fs:.1f}" text-anchor="middle" '
                     f'fill="{color}" font-weight="700">{pl.piece.name}</text>')
        note = " · ".join(n for n, on in (("(90°)", pl.rotated), ("(teskari)", pl.flipped)) if on)
        if note:
            parts.append(f'<text x="{cx:.1f}" y="{cy + fs * 1.2:.1f}" font-size="{fs * 0.8:.1f}" text-anchor="middle" '
                         f'fill="{color}">{note}</text>')
    parts.append(f'<text x="{W / 2:.1f}" y="-2.5" class="dim" text-anchor="middle">{result["usable_width"]:.0f} sm'
                 f'{" (buklangan: " + str(result["fabric_width"]) + " sm mato)" if result["folded"] else ""}</text>')
    parts.append(f'<text x="{W + 2:.1f}" y="{L / 2:.1f}" class="dim" transform="rotate(90 {W + 2:.1f} {L / 2:.1f})" text-anchor="middle">{L} sm</text>')
    parts.append("</svg>")
    return "".join(parts)


PDF_TEXT_UZ = {
    "sheets": "Andoza 1:1 masshtabda, {rows} qator × {cols} ustun = {n} varaq.",
    "print": "Chop etishda «Haqiqiy o'lcham / 100%» ni tanlang (moslashtirish o'chirilgan bo'lsin).",
    "square_check": "Pastdagi kvadrat aniq 10 × 10 sm bo'lishi kerak — chizg'ich bilan tekshiring.",
    "join": "Varaqlarni harf-raqam bo'yicha (A1, A2, B1...) yonma-yon qo'yib, chiziqlar ustma-ust tushadigan qilib yopishtiring.",
    "allowance": "Tikuv zaxirasi qo'shilgan: choklarga {seam} sm, etakka {hem} sm. Uzuq chiziq — tikiladigan chiziq.",
    "estimate": "Bu taxminiy andoza: avval arzon matodan sinab ko'ring.",
    "square_label": "10 × 10 sm sinov kvadrati",
    "on_fold": " · buklamaga",
}


def pattern_pdf(pieces: list[Piece], *, seam: float, hem: float, title: str, fonts_dir,
                text: dict | None = None, name=lambda s: s) -> bytes:
    """All pieces at 1:1 scale, tiled over A4 pages with page labels and a 10 cm test square.

    `text` overrides the instruction lines (PDF_TEXT_UZ keys) and `name` translates piece names.
    """
    tx = {**PDF_TEXT_UZ, **(text or {})}
    margin, gap = 10, 3  # mm
    # lay pieces side by side on one big canvas (cm -> mm)
    items, x = [], 0.0
    for p in pieces:
        cut = p.cut_outline(seam, hem)
        bx0, by0, bx1, by1 = bbox(cut)
        items.append((p, cut, x - bx0 * 10, -by0 * 10))
        x += (bx1 - bx0) * 10 + gap * 10
    canvas_w = x
    canvas_h = max((bbox(c)[3] - bbox(c)[1]) * 10 for _, c, _, _ in items) + 20

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(False)
    pdf.add_font("Sans", "", str(fonts_dir / "NotoSans-Regular.ttf"))
    pdf.add_font("Sans", "B", str(fonts_dir / "NotoSans-Bold.ttf"))
    page_w, page_h = 210 - 2 * margin, 297 - 2 * margin
    cols = max(1, int(-(-canvas_w // page_w)))
    rows = max(1, int(-(-canvas_h // page_h)))

    # cover page with instructions and test square
    pdf.add_page()
    pdf.set_font("Sans", "B", 16)
    pdf.set_xy(margin, margin)
    pdf.cell(0, 8, title)
    pdf.set_font("Sans", "", 10)
    pdf.set_xy(margin, margin + 12)
    pdf.multi_cell(page_w, 5.5, "\n".join([
        tx["sheets"].format(rows=rows, cols=cols, n=rows * cols), tx["print"], tx["square_check"], tx["join"],
        tx["allowance"].format(seam=f"{seam:g}", hem=f"{hem:g}"), tx["estimate"]]))
    pdf.set_draw_color(0, 0, 0)
    pdf.rect(margin, margin + 70, 100, 100)
    pdf.set_xy(margin, margin + 172)
    pdf.cell(100, 6, tx["square_label"], align="C")

    for r in range(rows):
        for c in range(cols):
            pdf.add_page()
            ox, oy = c * page_w, r * page_h
            pdf.set_draw_color(180, 180, 180)
            pdf.rect(margin, margin, page_w, page_h)
            pdf.set_font("Sans", "B", 9)
            pdf.set_text_color(120, 120, 120)
            pdf.set_xy(margin + 1, margin + 1)
            pdf.cell(20, 5, f"{chr(65 + r)}{c + 1}")
            pdf.set_text_color(0, 0, 0)
            for p, cut, dx, dy in items:
                def to_page(pt):
                    return margin + pt[0] * 10 + dx - ox, margin + pt[1] * 10 + dy - oy

                def visible(pts):
                    xs = [q[0] for q in pts]
                    ys = [q[1] for q in pts]
                    return max(xs) >= margin and min(xs) <= margin + page_w and max(ys) >= margin and min(ys) <= margin + page_h

                cut_pts = [to_page(q) for q in cut]
                if not visible(cut_pts):
                    continue
                pdf.set_draw_color(0, 0, 0)
                pdf.set_line_width(0.4)
                pdf.polyline(cut_pts + [cut_pts[0]])
                pdf.set_line_width(0.2)
                pdf.set_dash_pattern(dash=2, gap=1.5)
                stitch = [to_page(q) for q in p.points]
                pdf.polyline(stitch + [stitch[0]])
                pdf.set_dash_pattern()
                pdf.set_line_width(0.3)
                for a, b in p.marks:  # vitochkalar
                    a, b = to_page(a), to_page(b)
                    pdf.line(a[0], a[1], b[0], b[1])
                pdf.set_line_width(0.2)
                if p.grain:
                    a, b = to_page(p.grain[0]), to_page(p.grain[1])
                    pdf.line(a[0], a[1], b[0], b[1])
                cx = sum(q[0] for q in stitch) / len(stitch)
                cy = sum(q[1] for q in stitch) / len(stitch)
                if margin < cx < margin + page_w - 30 and margin < cy < margin + page_h - 10:
                    pdf.set_font("Sans", "B", 11)
                    pdf.set_xy(cx - 25, cy - 4)
                    pdf.cell(50, 6, name(p.name), align="C")
                    pdf.set_font("Sans", "", 8)
                    pdf.set_xy(cx - 25, cy + 2)
                    pdf.cell(50, 5, f"× {p.qty}" + (tx["on_fold"] if p.on_fold else ""), align="C")
            # page clip: white-out outside printable area so tiles join cleanly
            pdf.set_fill_color(255, 255, 255)
            pdf.rect(0, 0, 210, margin, "F")
            pdf.rect(0, 297 - margin, 210, margin, "F")
            pdf.rect(0, 0, margin, 297, "F")
            pdf.rect(210 - margin, 0, margin, 297, "F")
            pdf.set_draw_color(180, 180, 180)
            pdf.rect(margin, margin, page_w, page_h)
    return bytes(pdf.output())
