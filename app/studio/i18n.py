"""Russian version of the studio's built-in content (garments, home textiles, patterns, guides).

The content itself is written in Uzbek next to the formulas; content_ru.json maps each Uzbek text to Russian.
`st` returns the Russian text when the visitor chose Russian and a translation exists, otherwise the original.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from ..i18n import current_language

_FILE = Path(__file__).with_name("content_ru.json")


@lru_cache(maxsize=1)
def _ru() -> dict[str, str]:
    return json.loads(_FILE.read_text(encoding="utf-8"))


def st(text):
    if not isinstance(text, str) or current_language() != "ru":
        return text
    return _ru().get(text, text)


_SVG_WORDS = [("BUKLAMA", "СГИБ"), ("(teskari)", "(перевёрнуто)"), (" · buklamaga", " · на сгиб"), ("(buklangan: ", "(в сгибе: "),
              (" sm mato)", " см ткань)"), (" sm<", " см<"), (" sm (", " см (")]


def st_svg(svg):
    """Russian labels inside the generated pattern and layout drawings."""
    if not isinstance(svg, str) or current_language() != "ru":
        return svg
    for uz in ("ORQA BO'LAK", "OLD BO'LAK", "BELBOG'", "YENG"):
        ru = _ru().get(uz, uz)
        svg = (svg.replace(f">{uz}<", f">{ru}<").replace(f'">{uz} ', f'">{ru} ')
               .replace(f'aria-label="{uz}"', f'aria-label="{ru}"'))
    for uz, ru in _SVG_WORDS:
        svg = svg.replace(uz, ru)
    return svg
