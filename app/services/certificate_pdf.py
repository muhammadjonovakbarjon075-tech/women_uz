"""Render a course certificate as PDF (fpdf2, self-hosted Noto fonts)."""
from pathlib import Path

from fpdf import FPDF

from ..models import Certificate

FONTS = Path(__file__).resolve().parent.parent / "pdf_fonts"

# "Lavanda va tilla" palette (see docs/design.md); names kept for readability of the drawing code.
ANOR = (106, 61, 194)    # violet
INDIGO = (61, 42, 114)   # deep plum
ZAFARON = (217, 174, 63) # gold
TEXT = (34, 26, 56)
MUTED = (97, 88, 120)
LINEN = (251, 249, 255)  # white with a touch of lavender


def _girih_star(pdf: FPDF, cx: float, cy: float, r: float, medallion: bool = False) -> None:
    """Eight-pointed girih star (two overlapping squares), a classic Uzbek ornament."""
    pdf.set_fill_color(*ZAFARON)
    pdf.star(cx, cy, r * 0.72, r, 8, style="F")
    if medallion:
        pdf.set_draw_color(*ANOR)
        pdf.set_line_width(0.5)
        pdf.circle(cx, cy, r * 1.35, style="D")
        pdf.set_fill_color(*LINEN)
        pdf.circle(cx, cy, r * 0.5, style="F")
        pdf.set_fill_color(*ANOR)
        pdf.star(cx, cy, r * 0.22, r * 0.42, 8, style="F")


def render_certificate(cert: Certificate, verify_url: str) -> bytes:
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(False)
    pdf.add_font("Sans", "", str(FONTS / "NotoSans-Regular.ttf"))
    pdf.add_font("Sans", "B", str(FONTS / "NotoSans-Bold.ttf"))
    pdf.add_font("Serif", "B", str(FONTS / "NotoSerif-Bold.ttf"))
    pdf.add_page()
    w, h = pdf.w, pdf.h

    # linen background + double frame
    pdf.set_fill_color(*LINEN)
    pdf.rect(0, 0, w, h, "F")
    pdf.set_draw_color(*ANOR)
    pdf.set_line_width(1.2)
    pdf.rect(10, 10, w - 20, h - 20)
    # dashed "stitch" inner frame
    pdf.set_line_width(0.4)
    pdf.set_dash_pattern(dash=3, gap=2)
    pdf.rect(15, 15, w - 30, h - 30)
    pdf.set_dash_pattern()
    # gold accent band (the "gold thread")
    pdf.set_fill_color(*ZAFARON)
    pdf.rect(10, 10, w - 20, 4, "F")
    # girih stars: small ones in the corners, a medallion between date and number
    for cx, cy in ((22, 24), (w - 22, 24), (22, h - 22), (w - 22, h - 22)):
        _girih_star(pdf, cx, cy, 4.2)
    _girih_star(pdf, w / 2, 147, 8.5, medallion=True)

    pdf.set_text_color(*INDIGO)
    pdf.set_font("Sans", "B", 12)
    pdf.set_xy(0, 30)
    pdf.cell(w, 8, "WOMEN UZ  ·  AKADEMIYA", align="C")

    pdf.set_text_color(*ANOR)
    pdf.set_font("Serif", "B", 36)
    pdf.set_xy(0, 45)
    pdf.cell(w, 16, "SERTIFIKAT", align="C")

    pdf.set_text_color(*MUTED)
    pdf.set_font("Sans", "", 13)
    pdf.set_xy(0, 70)
    pdf.cell(w, 8, "Ushbu sertifikat", align="C")

    pdf.set_text_color(*TEXT)
    pdf.set_font("Serif", "B", 28)
    pdf.set_xy(20, 82)
    pdf.cell(w - 40, 14, cert.user.name, align="C")

    pdf.set_text_color(*MUTED)
    pdf.set_font("Sans", "", 13)
    pdf.set_xy(30, 102)
    pdf.multi_cell(
        w - 60, 7,
        f"Women UZ platformasidagi «{cert.craft.name}» onlayn kursining "
        f"barcha {cert.lessons_count} ta darsini va testlarini muvaffaqiyatli yakunlaganini tasdiqlaydi.",
        align="C",
    )

    pdf.set_font("Sans", "", 10)
    pdf.set_xy(30, 128)
    pdf.multi_cell(
        w - 60, 5,
        "Bu sertifikat onlayn kursni tugatganlikni bildiradi va davlat namunasidagi diplom yoki malaka hujjati emas.",
        align="C",
    )

    pdf.set_text_color(*TEXT)
    pdf.set_font("Sans", "B", 11)
    pdf.set_xy(30, 160)
    pdf.cell(100, 6, f"Sana: {cert.issued_at.strftime('%d.%m.%Y')}")
    pdf.set_xy(w - 130, 160)
    pdf.cell(100, 6, f"Raqam: {cert.code}", align="R")
    pdf.set_font("Sans", "", 9)
    pdf.set_text_color(*MUTED)
    pdf.set_xy(0, 172)
    pdf.cell(w, 5, f"Haqiqiyligini tekshirish: {verify_url}", align="C")

    return bytes(pdf.output())
