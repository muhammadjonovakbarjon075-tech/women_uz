"""Render a course certificate as PDF (fpdf2, self-hosted Noto fonts).

Design "Oq, lavanda, pushti va tilla" (see docs/design.md): white sheet, light-violet frame with an
atlas-style diamond border, bright light pink and gold accents, and a round medallion with the
craft's own pictogram at the top (app/static/cert_icons/<craft slug>.png).
"""
from pathlib import Path

from fpdf import FPDF

from ..models import Certificate

FONTS = Path(__file__).resolve().parent.parent / "pdf_fonts"
ICONS = Path(__file__).resolve().parent.parent / "static" / "cert_icons"

WHITE = (255, 255, 255)
LAVENDER = (241, 234, 255)   # light violet frame
LILAC = (196, 172, 252)
VIOLET = (124, 77, 219)
PLUM = (61, 42, 114)
PINK = (255, 112, 175)       # bright light pink
PINK_SOFT = (255, 214, 233)
GOLD = (229, 172, 46)
GOLD_SOFT = (255, 226, 150)
TEXT = (40, 30, 64)
MUTED = (112, 100, 138)


def craft_icon(slug: str | None) -> Path:
    """Medallion for the craft; a generic award medallion for crafts added later."""
    path = ICONS / f"{slug}.png"
    return path if slug and path.is_file() else ICONS / "default.png"


def _diamond(pdf: FPDF, cx: float, cy: float, rx: float, ry: float, color) -> None:
    pdf.set_fill_color(*color)
    pdf.polygon([(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)], style="F")


def _girih_star(pdf: FPDF, cx: float, cy: float, r: float) -> None:
    """Eight-pointed girih star, a classic Uzbek ornament, with a pink heart."""
    pdf.set_fill_color(*GOLD)
    pdf.star(cx, cy, r * 0.72, r, 8, style="F")
    pdf.set_fill_color(*WHITE)
    pdf.circle(cx, cy, r * 0.42, style="F")
    pdf.set_fill_color(*PINK)
    pdf.circle(cx, cy, r * 0.26, style="F")


def _atlas_border(pdf: FPDF, w: float, h: float, band: float) -> None:
    """Chain of ikat-like diamonds running along the light-violet frame."""
    colors = (PINK, GOLD, LILAC)
    step = 7.0
    mid = band / 2
    for axis_len, horizontal in ((w, True), (h, False)):
        n = int((axis_len - 2 * band) // step)
        start = (axis_len - (n - 1) * step) / 2
        for i in range(n):
            p = start + i * step
            color = colors[i % 3]
            if horizontal:
                for y in (mid, h - mid):
                    _diamond(pdf, p, y, 2.3, 2.9, color)
                    _diamond(pdf, p, y, 0.8, 1.0, WHITE)
            else:
                for x in (mid, w - mid):
                    _diamond(pdf, x, p, 2.9, 2.3, color)
                    _diamond(pdf, x, p, 1.0, 0.8, WHITE)


def _fit_font(pdf: FPDF, family: str, style: str, size: float, text: str, max_w: float) -> None:
    while size > 14:
        pdf.set_font(family, style, size)
        if pdf.get_string_width(text) <= max_w:
            return
        size -= 1
    pdf.set_font(family, style, size)


def _ornament_line(pdf: FPDF, cx: float, y: float, half: float) -> None:
    pdf.set_draw_color(*GOLD)
    pdf.set_line_width(0.6)
    pdf.line(cx - half, y, cx - 5, y)
    pdf.line(cx + 5, y, cx + half, y)
    _diamond(pdf, cx, y, 3.2, 3.2, PINK)
    _diamond(pdf, cx, y, 1.2, 1.2, WHITE)
    for s in (-1, 1):
        _diamond(pdf, cx + s * (half + 2.5), y, 1.4, 1.4, GOLD)


def render_certificate(cert: Certificate, verify_url: str) -> bytes:
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(False)
    pdf.add_font("Sans", "", str(FONTS / "NotoSans-Regular.ttf"))
    pdf.add_font("Sans", "B", str(FONTS / "NotoSans-Bold.ttf"))
    pdf.add_font("Serif", "B", str(FONTS / "NotoSerif-Bold.ttf"))
    pdf.add_page()
    w, h = pdf.w, pdf.h
    band = 9.0

    # frame: light-violet band with an atlas diamond chain, gold line, pink "stitch" line
    pdf.set_fill_color(*LAVENDER)
    pdf.rect(0, 0, w, h, "F")
    _atlas_border(pdf, w, h, band)
    pdf.set_fill_color(*WHITE)
    pdf.rect(band, band, w - 2 * band, h - 2 * band, "F")
    # soft lavender and pink glows in the corners (kept inside the white sheet)
    with pdf.local_context(fill_opacity=0.6):
        for (gx, gy), color in (((band + 16, band + 16), LAVENDER), ((w - band - 16, h - band - 16), LAVENDER),
                                ((w - band - 16, band + 16), PINK_SOFT), ((band + 16, h - band - 16), PINK_SOFT)):
            pdf.set_fill_color(*color)
            pdf.circle(gx, gy, 15, style="F")
    pdf.set_draw_color(*GOLD)
    pdf.set_line_width(0.9)
    pdf.rect(band, band, w - 2 * band, h - 2 * band)
    pdf.set_draw_color(*PINK)
    pdf.set_line_width(0.35)
    pdf.set_dash_pattern(dash=2.5, gap=1.8)
    pdf.rect(band + 3.5, band + 3.5, w - 2 * band - 7, h - 2 * band - 7)
    pdf.set_dash_pattern()

    for cx, cy in ((band + 11, band + 11), (w - band - 11, band + 11),
                   (band + 11, h - band - 11), (w - band - 11, h - band - 11)):
        _girih_star(pdf, cx, cy, 5)

    # craft medallion
    slug = getattr(cert.craft, "slug", None)
    pdf.image(str(craft_icon(slug)), x=w / 2 - 17, y=15, w=34, h=34)

    pdf.set_text_color(*VIOLET)
    pdf.set_font("Sans", "B", 10)
    pdf.set_char_spacing(2.5)
    pdf.set_xy(0, 51)
    pdf.cell(w, 6, "WOMEN UZ  ·  AKADEMIYA", align="C")
    pdf.set_char_spacing(4)
    pdf.set_font("Serif", "B", 36)
    pdf.set_xy(0, 58)
    pdf.cell(w, 16, "SERTIFIKAT", align="C")
    pdf.set_char_spacing(0)
    _ornament_line(pdf, w / 2, 79, 42)

    pdf.set_text_color(*MUTED)
    pdf.set_font("Sans", "", 12)
    pdf.set_xy(0, 84)
    pdf.cell(w, 7, "Ushbu sertifikat", align="C")

    name = cert.user.name
    pdf.set_text_color(*PLUM)
    _fit_font(pdf, "Serif", "B", 30, name, w - 70)
    pdf.set_xy(35, 92)
    pdf.cell(w - 70, 15, name, align="C")
    name_w = min(pdf.get_string_width(name), w - 70) / 2 + 10
    pdf.set_draw_color(*PINK)
    pdf.set_line_width(0.8)
    pdf.line(w / 2 - name_w, 109, w / 2 + name_w, 109)

    pdf.set_text_color(*TEXT)
    pdf.set_font("Sans", "", 12.5)
    pdf.set_xy(38, 114)
    pdf.multi_cell(
        w - 76, 6.8,
        f"Women UZ platformasidagi **«{cert.craft.name}»** onlayn kursining "
        f"barcha {cert.lessons_count} ta darsini va testlarini muvaffaqiyatli yakunlaganini tasdiqlaydi.",
        align="C", markdown=True,
    )

    pdf.set_text_color(*MUTED)
    pdf.set_font("Sans", "", 8.5)
    pdf.set_xy(40, 136)
    pdf.multi_cell(
        w - 80, 4.5,
        "Bu sertifikat onlayn kursni tugatganlikni bildiradi va davlat namunasidagi diplom yoki malaka hujjati emas.",
        align="C",
    )

    # bottom row: date · seal · number
    y = 160
    for x0, label, value in ((42, "Sana", cert.issued_at.strftime("%d.%m.%Y")), (w - 112, "Raqam", cert.code)):
        pdf.set_text_color(*TEXT)
        pdf.set_font("Sans", "B", 12)
        pdf.set_xy(x0, y)
        pdf.cell(70, 6, value, align="C")
        pdf.set_draw_color(*LILAC)
        pdf.set_line_width(0.5)
        pdf.line(x0 + 6, y + 8, x0 + 64, y + 8)
        pdf.set_text_color(*VIOLET)
        pdf.set_font("Sans", "", 8.5)
        pdf.set_char_spacing(1.5)
        pdf.set_xy(x0, y + 9.5)
        pdf.cell(70, 5, label.upper(), align="C")
        pdf.set_char_spacing(0)

    cx, cy = w / 2, y + 5
    pdf.set_fill_color(*GOLD_SOFT)
    pdf.circle(cx, cy, 15, style="F")
    pdf.set_fill_color(*GOLD)
    pdf.star(cx, cy, 9.5, 13.5, 16, style="F")
    pdf.set_fill_color(*WHITE)
    pdf.circle(cx, cy, 8.2, style="F")
    pdf.set_draw_color(*PINK)
    pdf.set_line_width(0.5)
    pdf.circle(cx, cy, 7, style="D")
    pdf.set_fill_color(*VIOLET)
    pdf.star(cx, cy, 2.6, 5.2, 8, style="F")

    pdf.set_text_color(*MUTED)
    pdf.set_font("Sans", "", 8)
    pdf.set_xy(0, 184)
    pdf.cell(w, 5, f"Haqiqiyligini tekshirish: {verify_url}", align="C")

    return bytes(pdf.output())
