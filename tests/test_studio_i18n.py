"""Russian version of the studio's built-in content."""
import html

import pytest

from app.studio import garments as G
from app.studio import guides
from app.studio import simple as S
from app.studio.formulas import measurements as M
from app.studio.i18n import _ru


def all_content_strings():
    out = []
    for g in G.GARMENTS.values():
        out += [g["name"], g["desc"], g["avoid"], *g["fabrics"], *g["tools"], *g.get("tools_sleeveless", []),
                *g["warnings"].values()]
        for a, b in g["steps"] + g.get("steps_sleeveless", []):
            out += [a, b]
    out += list(G.CHECK_LABELS.values())
    for label, hint, *_ in M.FIELDS.values():
        out += [label, hint]
    for catalog in (S.HOME_ITEMS, S.PATTERNS):
        for item in catalog.values():
            out += [item["name"], item["desc"], *item["tips"], *item["tools"], *item["steps"]]
            out += [x for f in item["fields"] for x in (f.label, f.hint) if x]
            out += [c.name for c in item["cuts"]({f.key: f.default for f in item["fields"]})]
    out += [t for _, t in guides.MEASURE_STEPS] + guides.MEASURE_TIPS
    for r in guides.REPAIRS:
        out += [r["title"], r["time"], *r["tools"], *r["steps"]]
    return [s for s in out if s]


def test_every_studio_text_has_russian():
    missing = [s for s in all_content_strings() if s not in _ru()]
    assert not missing, missing[:10]


def test_russian_texts_are_cyrillic():
    latin_only = [ru for ru in _ru().values() if not any("а" <= ch.lower() <= "я" for ch in ru)]
    assert not latin_only, latin_only[:10]


@pytest.mark.parametrize("url, uz_text, ru_text", [
    ("/studiya/", "Oddiy ko'ylak", "Простое платье"),
    ("/studiya/uy-buyumlari/parda", "Karniz uzunligi", "Длина карниза"),
    ("/studiya/oddiy-andoza/sumka", "Sumka eni", "Ширина сумки"),
    ("/studiya/tamirlash", "Tugma qadash", "Пришить пуговицу"),
    ("/studiya/olcham-olish", "Bel aylanasi", "Обхват талии"),
    ("/studiya/kuylak", "Ko'krak aylanasi", "Обхват груди"),
])
def test_pages_follow_chosen_language(client, url, uz_text, ru_text):
    page = html.unescape(client.get(url).get_data(as_text=True))
    assert uz_text in page and ru_text not in page
    client.post("/til/ru")
    page = html.unescape(client.get(url).get_data(as_text=True))
    assert ru_text in page and uz_text not in page


def test_pattern_drawings_follow_language(client):
    from .test_studio import FORM
    client.post("/til/ru")
    page = html.unescape(client.post("/studiya/kuylak", data=FORM).get_data(as_text=True))
    assert "ПЕРЕД" in page and "СПИНКА" in page and "СГИБ" in page
    assert "OLD BO'LAK" not in page and "BUKLAMA" not in page


def test_pattern_pdf_follows_language(client, monkeypatch):
    from app.studio import render

    from .test_studio import FORM
    seen = {}
    real = render.pattern_pdf

    def spy(pieces, **kw):
        seen.update(kw)
        return real(pieces, **kw)

    monkeypatch.setattr(render, "pattern_pdf", spy)
    client.post("/til/ru")
    resp = client.post("/studiya/kuylak/andoza.pdf", data=FORM)
    assert resp.status_code == 200 and resp.data[:4] == b"%PDF"
    assert seen["title"] == "Women UZ — выкройка: Простое платье"
    from app.studio.i18n import st
    assert "см" in seen["text"]["square_label"] and seen["name"] is st
