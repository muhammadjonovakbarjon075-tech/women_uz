"""Aqlli kalkulyator: turns a plain sentence ("atlasdan 10 ta ko'ylak tikmoqchiman") into a DRAFT list of
materials with approximate prices. The AI only drafts: the person edits every row, and the price is always
calculated on the server with the usual formulas. Without GEMINI_API_KEY this feature is hidden."""
import json
import logging
import os
from decimal import Decimal, InvalidOperation

import requests

from . import ValidationError, clean_text

logger = logging.getLogger(__name__)
REQUEST_TIMEOUT = 40
RETRY_NEXT_MODEL = {400, 404, 429, 500, 503}

PROMPT = """O'zbekistondagi uy hunarmandi ayol shunday yozdi: «{idea}».
U BITTA mahsulot tayyorlash uchun kerak bo'ladigan materiallarni va taxminiy narxlarni bilmoqchi.
JSON qaytar:
- product: mahsulot nomi (qisqa, o'zbekcha)
- per_items: foydalanuvchi aytgan dona soni (aytilmagan bo'lsa 1) — materiallar BITTA dona uchun yoziladi
- materials: 3–10 ta material; har birida name (o'zbekcha), qty (bitta dona uchun miqdor), unit (dona, metr, gramm, litr...),
  price (bitta birlik narxi, so'mda, O'zbekiston bozoridagi o'rtacha taxminiy narx, butun son)
- hours: bitta donaga ketadigan taxminiy ish vaqti (soat)
Bilmasang narxni 0 qo'y. O'ylab topilgan aniq do'kon nomlari yozma."""

SCHEMA = {
    "type": "object",
    "properties": {
        "product": {"type": "string"},
        "per_items": {"type": "integer"},
        "materials": {"type": "array", "items": {"type": "object", "properties": {
            "name": {"type": "string"}, "qty": {"type": "number"}, "unit": {"type": "string"},
            "price": {"type": "number"}}, "required": ["name", "qty", "price"]}},
        "hours": {"type": "number"},
    },
    "required": ["product", "materials"],
}


class DraftError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def available() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY"))


def _num(value, lo, hi, default="0") -> str:
    try:
        d = Decimal(str(value))
        if not d.is_finite() or not (lo <= d <= hi):
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        d = Decimal(default)
    d = d.quantize(Decimal("1")) if d >= 10 else d.normalize()
    return format(d, "f")


def sanitize(raw: dict, max_rows: int = 12) -> dict:
    if not isinstance(raw, dict):
        raise DraftError("unreadable")
    rows = []
    for m in (raw.get("materials") or [])[:max_rows]:
        if not isinstance(m, dict):
            continue
        name = clean_text(m.get("name"), max_len=40)
        unit = clean_text(m.get("unit"), max_len=12)
        if not name:
            continue
        rows.append({"name": f"{name} ({unit})" if unit else name,
                     "qty": _num(m.get("qty"), 0, 100000, "1"),
                     "price": _num(m.get("price"), 0, 100000000)})
    if not rows:
        raise DraftError("unreadable")
    return {"product": clean_text(raw.get("product"), max_len=60) or "Mahsulot",
            "rows": rows, "hours": _num(raw.get("hours"), 0, 500, "1")}


def draft(idea: str) -> dict:
    idea = clean_text(idea, max_len=300)
    if len(idea) < 5:
        raise ValidationError({"idea": "err.calc_idea"})
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        raise DraftError("not_configured")
    first = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest")
    fallbacks = os.environ.get("GEMINI_FALLBACK_MODELS", "gemini-flash-latest,gemini-2.5-flash")
    models = list(dict.fromkeys([first] + [m.strip() for m in fallbacks.split(",") if m.strip()]))
    body = {"contents": [{"role": "user", "parts": [{"text": PROMPT.format(idea=idea.replace("«", "").replace("»", ""))}]}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1200, "responseMimeType": "application/json",
                                 "responseSchema": SCHEMA}}
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            resp = requests.post(url, json=body, timeout=REQUEST_TIMEOUT, headers={"x-goog-api-key": key})
        except (requests.Timeout, requests.ConnectionError):
            continue
        if resp.status_code in RETRY_NEXT_MODEL:
            continue
        if not resp.ok:
            break
        try:
            parts = resp.json()["candidates"][0]["content"]["parts"]
            return sanitize(json.loads("".join(p.get("text", "") for p in parts)))
        except DraftError:
            raise
        except (KeyError, IndexError, TypeError, ValueError):
            continue
    raise DraftError("unavailable")
