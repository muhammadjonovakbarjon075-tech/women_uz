"""Fason rasmidan andoza: AI kiyim rasmini tahlil qiladi, studiya esa eng yaqin andozani o'lcham bo'yicha chizadi.

Halol chegaralar:
- AI faqat fasonni tasvirlaydi va studiyadagi uch asosiy andozadan (ko'ylak, yubka, shim) eng yaqinini tanlaydi.
  Andozaning o'zi har doim tekshirilgan formulalar bilan chiziladi, AI chizmaydi.
- AI javobi hech qachon to'g'ridan-to'g'ri ishlatilmaydi: faqat ruxsat etilgan qiymatlar qabul qilinadi,
  matnlar qisqartiriladi.
- Rasm saqlanmaydi: xotirada kichraytiriladi (EXIF va joylashuv ma'lumoti olib tashlanadi), tahlilga yuboriladi va
  tashlab yuboriladi.
"""
from __future__ import annotations

import base64
import io
import json
import logging
import os

import requests

from . import ValidationError, clean_text
from .ai import RETRY_NEXT_MODEL, describe_error

logger = logging.getLogger(__name__)

MAX_SIDE = 1024
REQUEST_TIMEOUT = (10, 40)

GARMENTS = ("kuylak", "yubka", "shim")
LENGTHS = ("mini", "tizza", "midi", "maxi")
SLEEVES = ("uzun", "uch_chorak", "kalta", "yengsiz")
FITS = ("tor", "oddiy", "keng")
WAISTS = ("belli", "erkin")

# Fason belgisi -> studiya formasi qiymati (sm). Odatdagi bo'y (taxminan 160–168 sm) uchun boshlang'ich qiymatlar;
# ayol uzunlikni o'ziga moslab o'zgartiradi.
DRESS_LENGTH = {"mini": 85, "tizza": 100, "midi": 115, "maxi": 135}
SKIRT_LENGTH = {"mini": 42, "tizza": 58, "midi": 75, "maxi": 95}
PANTS_LENGTH = {"mini": 100, "tizza": 62, "midi": 88, "maxi": 100}
SLEEVE_LENGTH = {"uzun": 58, "uch_chorak": 42, "kalta": 22}
DRESS_FLARE = {"tor": 1, "oddiy": 4, "keng": 9}
PANTS_BOTTOM = {"tor": 34, "oddiy": 40, "keng": 54}

PROMPT = """Sen tajribali tikuvchi-konstruktorsan. Rasmdagi ayollar kiyimini ko'rib, uni oddiy o'zbek tilida (lotin) tasvirla.
Faqat JSON qaytar. Maydonlar:
- garment: rasmdagi asosiy kiyim. "kuylak" (ko'ylak, sarafan, xalat), "yubka", "shim" yoki "boshqa" (kiyim emas yoki boshqa narsa: kurtka, palto, sumka, odam yo'q va hokazo).
- summary: 1–2 jumla, fason qanday (siluet, yoqa, yeng, uzunlik).
- length: "mini" (tizzadan yuqori), "tizza", "midi" (boldirgacha), "maxi" (to'piqgacha). Shim uchun: maxi = to'liq, midi = 7/8, tizza = tizzagacha.
- sleeve: "uzun", "uch_chorak", "kalta" yoki "yengsiz". Yubka va shim uchun "yengsiz".
- fit: "tor", "oddiy" yoki "keng" — etak yoki pochaning kengligi.
- waist: ko'ylak belga moslangan (beli qisilgan, vitochkali yoki kesik belli) bo'lsa "belli", tekis yoki keng tushadigan bo'lsa "erkin". Yubka va shim uchun "erkin".
- fabrics: mos matolar, 2–3 ta qisqa nom.
- details: oddiy andozada yo'q, lekin rasmdagi fasonda bor elementlar (masalan: "burma yoqa", "volan", "bel bog'ich", "belbog'", "cho'ntak", "shlitsa", "kesik bel choki", "tugmalar"). summary'da tilga olingan har bir shunday element shu ro'yxatda ham bo'lishi shart. Haqiqatan yo'q bo'lsagina bo'sh ro'yxat. Ko'pi bilan 4 ta.
- extra_steps: details'dagi har bir element uchun kamida bitta qadam: uni oddiy andozaga qanday qo'shish (o'lchami sm da) va qanday tikish. Qisqa, aniq, ko'pi bilan 6 ta, har biri 1–2 jumla.
O'ylab topma: rasmda aniq ko'rinmagan narsani yozma. Narx, brend va odam haqida hech narsa yozma."""

SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "garment": {"type": "STRING", "enum": [*GARMENTS, "boshqa"]},
        "summary": {"type": "STRING"},
        "length": {"type": "STRING", "enum": list(LENGTHS)},
        "sleeve": {"type": "STRING", "enum": list(SLEEVES)},
        "fit": {"type": "STRING", "enum": list(FITS)},
        "waist": {"type": "STRING", "enum": list(WAISTS)},
        "fabrics": {"type": "ARRAY", "items": {"type": "STRING"}},
        "details": {"type": "ARRAY", "items": {"type": "STRING"}},
        "extra_steps": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": ["garment", "summary", "length", "sleeve", "fit", "waist", "fabrics", "details", "extra_steps"],
}


class StyleError(Exception):
    """code: not_configured | unavailable | not_garment"""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def prepare_image(data: bytes) -> bytes:
    """Rasmni tekshiradi, kichraytiradi va EXIF'siz JPEG qiladi. Noto'g'ri fayl -> ValidationError."""
    from PIL import Image, ImageOps, UnidentifiedImageError

    if not data:
        raise ValidationError({"photo": "err.photo_missing"})
    try:
        with Image.open(io.BytesIO(data)) as probe:
            probe.verify()
        img = Image.open(io.BytesIO(data))
        if img.format not in ("JPEG", "PNG", "WEBP"):
            raise ValidationError({"photo": "err.photo_format"})
        img = ImageOps.exif_transpose(img).convert("RGB")
    except ValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise ValidationError({"photo": "err.photo_format"}) from None
    if min(img.size) < 120:
        raise ValidationError({"photo": "err.style_photo_small"})
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=85)  # no exif= argument: location and camera data are dropped
    return out.getvalue()


def _clean_list(value, *, items: int, max_len: int) -> list[str]:
    if not isinstance(value, list):
        return []
    out = []
    for v in value:
        text = clean_text(v if isinstance(v, str) else "", max_len=max_len)[:max_len]
        if text:
            out.append(text)
        if len(out) >= items:
            break
    return out


def sanitize(raw) -> dict:
    """AI javobidan faqat ruxsat etilgan qiymatlarni oladi."""
    if not isinstance(raw, dict):
        raise StyleError("unavailable")
    garment = raw.get("garment")
    if garment not in GARMENTS:
        raise StyleError("not_garment")
    pick = lambda key, allowed, default: raw.get(key) if raw.get(key) in allowed else default  # noqa: E731
    sleeve = pick("sleeve", SLEEVES, "uzun") if garment == "kuylak" else "yengsiz"
    return {
        "garment": garment,
        "summary": clean_text(raw.get("summary") if isinstance(raw.get("summary"), str) else "", max_len=300)[:300],
        "length": pick("length", LENGTHS, "tizza"),
        "sleeve": sleeve,
        "fit": pick("fit", FITS, "oddiy"),
        "waist": pick("waist", WAISTS, "erkin") if garment == "kuylak" else "erkin",
        "fabrics": _clean_list(raw.get("fabrics"), items=3, max_len=40),
        "details": _clean_list(raw.get("details"), items=4, max_len=80),
        "extra_steps": _clean_list(raw.get("extra_steps"), items=6, max_len=220),
    }


def form_values(style: dict) -> dict[str, str]:
    """Fason belgilarini studiya formasiga aylantiradi (faqat uzunlik, yeng va kenglik)."""
    g, length, fit = style["garment"], style["length"], style["fit"]
    if g == "kuylak":
        values = {"dress_length": DRESS_LENGTH[length], "flare": DRESS_FLARE[fit],
                  "silhouette": "fitted" if style.get("waist") == "belli" else "free"}
        if style["sleeve"] == "yengsiz":
            values["sleeve_style"] = "none"
        else:
            values.update(sleeve_style="sleeve", sleeve_length=SLEEVE_LENGTH[style["sleeve"]])
    elif g == "yubka":
        values = {"skirt_length": SKIRT_LENGTH[length]}
    else:
        values = {"pants_length": PANTS_LENGTH[length], "bottom": PANTS_BOTTOM[fit]}
    return {k: f"{v:g}" if isinstance(v, (int, float)) else v for k, v in values.items()}


def analyze(jpeg: bytes) -> dict:
    """Gemini'dan fason tahlilini oladi (modellar navbat bilan). Natija sanitize() dan o'tgan bo'ladi."""
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        raise StyleError("not_configured")
    first = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest")
    fallbacks = os.environ.get("GEMINI_FALLBACK_MODELS", "gemini-flash-latest,gemini-2.5-flash")
    models = list(dict.fromkeys([first] + [m.strip() for m in fallbacks.split(",") if m.strip()]))
    body = {
        "contents": [{"role": "user", "parts": [
            {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(jpeg).decode()}},
            {"text": PROMPT},
        ]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1200, "responseMimeType": "application/json",
                             "responseSchema": SCHEMA},
    }
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            resp = requests.post(url, json=body, timeout=REQUEST_TIMEOUT, headers={"x-goog-api-key": key})
        except (requests.Timeout, requests.ConnectionError) as exc:
            logger.warning("Style analysis: model %s did not answer: %s", model, describe_error(exc))
            continue
        if resp.status_code in RETRY_NEXT_MODEL or resp.status_code == 400:
            logger.warning("Style analysis: model %s returned HTTP %s", model, resp.status_code)
            continue
        if not resp.ok:
            logger.warning("Style analysis failed: HTTP %s", resp.status_code)
            break
        try:
            parts = resp.json()["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts)
            return sanitize(json.loads(text))
        except StyleError:
            raise
        except (KeyError, IndexError, TypeError, ValueError):
            logger.warning("Style analysis: model %s returned an unreadable answer", model)
            continue
    raise StyleError("unavailable")
