"""Ovozli boshqaruv: speech -> text (Gemini, on the server), text -> one command from a fixed list,
and reading text aloud (Azure neural voice if configured, otherwise the browser's own voice).

Audio is kept only in memory for the one request and is never stored or logged. The model can only pick a
command from COMMANDS; anything else is refused, and every URL is built here, never taken from the model.
"""
import base64
import hashlib
import json
import logging
import os
import re
from collections import OrderedDict
from decimal import Decimal, InvalidOperation

import requests

from . import ValidationError, clean_text

logger = logging.getLogger(__name__)

AUDIO_MAX_BYTES = 1_000_000          # ~10 seconds of compressed speech
AUDIO_TYPES = ("audio/webm", "audio/ogg", "audio/mp4", "audio/mpeg", "audio/wav", "audio/x-wav", "audio/aac")
TEXT_MAX = 300
REQUEST_TIMEOUT = 30
RETRY_NEXT_MODEL = {400, 404, 429, 500, 503}

# command -> (endpoint, kwargs). Keywords are matched on a simplified transcript (lower case, no apostrophes).
COMMANDS = {
    "home": ("main.index", {}),
    "academy": ("academy.index", {}),
    "studio": ("studio.index", {}),
    "dress": ("studio.garment", {"slug": "kuylak"}),
    "skirt": ("studio.garment", {"slug": "yubka"}),
    "pants": ("studio.garment", {"slug": "shim"}),
    "my_garments": ("studio.my_garments", {}),
    "catalog": ("studio.catalog", {}),
    "calculator": ("calculator.index", {}),
    "market": ("market.index", {}),
    "sell": ("market.new", {}),
    "orders": ("orders.index", {}),
    "ai": ("ai.index", {}),
    "opportunities": ("opportunities.index", {}),
    "guide": ("mahalla.guide", {}),
    "mahalla": ("mahalla.index", {}),
}
CRAFTS = {
    "tikuvchilik": ("tikuv", "tikuvchilik"), "handmade": ("handmade", "bisser", "munchoq"),
    "pazandalik": ("pazandalik", "pishiriq", "tort"), "smm": ("smm", "instagram"),
    "chocoberry": ("chocoberry", "shokolad", "qulupnay"), "epoksid-smola": ("epoksid", "smola"),
    "gips": ("gips",), "xattotlik": ("xattot",), "toquvchilik": ("toquv", "spitsa", "kryuchok"),
    "gozallik-saloni": ("gozallik", "manikyur", "makiyaj"), "stilist": ("stilist",),
    "ayol-mentorlar": ("biznesga qadam", "mentor"),
}
KEYWORDS = [  # (command, words) — the first match wins, so specific ones come first
    ("my_garments", ("mening kiyim", "saqlangan kiyim")),
    ("catalog", ("katalog",)),
    ("dress", ("koylak hisobla", "koylak andoza", "koylak tik")),
    ("skirt", ("yubka",)),
    ("pants", ("shim",)),
    ("sell", ("elon ber", "sotmoqchiman", "sotish")),
    ("calculator", ("kalkulyator", "narx hisobla", "hisobla")),
    ("studio", ("studiya", "studio", "andoza")),
    ("market", ("bozor",)),
    ("orders", ("buyurtma",)),
    ("ai", ("maslahat", "suniy intellekt", " ai")),
    ("opportunities", ("imkoniyat", "grant")),
    ("guide", ("yoriqnoma", "kredit", "subsidiya", "soliq")),
    ("mahalla", ("mahalla",)),
    ("academy", ("akademiya", "kurs", "dars")),
    ("home", ("bosh sahifa", "asosiy sahifa", "uyga")),
]
PAGE_ACTIONS = {  # handled in the browser on the current page
    "next": ("keyingi",), "back": ("orqaga", "ortga"), "read": ("oqib ber", "oqi", "ovoz chiqarib"),
    "help": ("yordam", "nima deyish"), "search": ("qidir", "top "),
}
CALC_FIELDS = ("material_cost", "hours_per_item", "hourly_rate", "monthly_overhead", "items_per_month", "margin_percent")


class VoiceError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def stt_available() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY"))


def tts_provider() -> str:
    return "azure" if os.environ.get("AZURE_SPEECH_KEY") and os.environ.get("AZURE_SPEECH_REGION") else "browser"


def simplify(text: str) -> str:
    text = (text or "").lower().replace("ʻ", "").replace("'", "").replace("’", "").replace("‘", "").replace("`", "")
    return " " + re.sub(r"[^a-zа-яё0-9 ]+", " ", text).strip() + " "


def _gemini(parts, *, schema=None, max_tokens=300) -> str:
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        raise VoiceError("not_configured")
    first = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest")
    fallbacks = os.environ.get("GEMINI_FALLBACK_MODELS", "gemini-flash-latest,gemini-2.5-flash")
    config = {"temperature": 0, "maxOutputTokens": max_tokens}
    if schema:
        config.update(responseMimeType="application/json", responseSchema=schema)
    body = {"contents": [{"role": "user", "parts": parts}], "generationConfig": config}
    for model in list(dict.fromkeys([first] + [m.strip() for m in fallbacks.split(",") if m.strip()])):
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
            return "".join(p.get("text", "") for p in resp.json()["candidates"][0]["content"]["parts"]).strip()
        except (KeyError, IndexError, TypeError, ValueError):
            continue
    raise VoiceError("unavailable")


def transcribe(audio: bytes, mime: str, lang: str = "uz") -> str:
    """Speech to text. The audio lives only in this function's memory."""
    mime = (mime or "").split(";")[0].strip().lower()
    if mime not in AUDIO_TYPES:
        raise ValidationError({"audio": "err.voice_format"})
    if not audio or len(audio) > AUDIO_MAX_BYTES:
        raise ValidationError({"audio": "err.voice_size"})
    language = "o'zbek (lotin yozuvida)" if lang != "ru" else "rus"
    text = _gemini([
        {"inline_data": {"mime_type": mime, "data": base64.b64encode(audio).decode()}},
        {"text": f"Bu ovozli yozuvdagi gapni {language} tilida so'zma-so'z yozib ber. Faqat gapning o'zini yoz, "
                 f"izoh qo'shma. Gap eshitilmasa, bo'sh javob qaytar."},
    ], max_tokens=200)
    return clean_text(text, max_len=TEXT_MAX)


def _match(simple: str) -> tuple[str | None, dict]:
    for action, words in PAGE_ACTIONS.items():
        for w in words:
            if f" {w}" in simple:
                arg = simple.split(w, 1)[1].strip() if action == "search" else ""
                return f"page:{action}", ({"q": arg[:60]} if arg else {})
    for slug, words in CRAFTS.items():
        if any(w in simple for w in words) and ("dars" in simple or "kurs" in simple or "och" in simple):
            return "craft", {"slug": slug}
    for cmd, words in KEYWORDS:
        if any(w in simple for w in words):
            return cmd, {}
    return None, {}


def _ai_pick(text: str) -> str | None:
    schema = {"type": "object", "properties": {"command": {"type": "string", "enum": list(COMMANDS) + ["none"]}},
              "required": ["command"]}
    menu = ", ".join(COMMANDS)
    raw = _gemini([{"text": f"Foydalanuvchi saytda shunday dedi: «{text}». Quyidagi buyruqlardan qaysi biri u "
                            f"so'ragan sahifa? Faqat ro'yxatdan tanla: {menu}. Mos kelmasa — none."}], schema=schema)
    try:
        cmd = json.loads(raw).get("command")
    except (ValueError, AttributeError):
        return None
    return cmd if cmd in COMMANDS else None


def intent(text: str, url_for, *, use_ai=True) -> dict:
    """One command for what was said. confident=False means: ask "Did you mean ...?" first."""
    text = clean_text(text, max_len=TEXT_MAX)
    if not text:
        return {"action": "none", "text": ""}
    simple = simplify(text)
    cmd, args = _match(simple)
    confident = cmd is not None
    if cmd is None and use_ai and stt_available():
        try:
            cmd = _ai_pick(text)
        except VoiceError:
            cmd = None
    if cmd is None:
        return {"action": "none", "text": text}
    if cmd.startswith("page:"):
        return {"action": cmd.split(":", 1)[1], "text": text, "confident": True, **args}
    if cmd == "craft":
        return {"action": "go", "command": "craft", "url": url_for("academy.craft", slug=args["slug"]),
                "text": text, "confident": True}
    endpoint, kwargs = COMMANDS[cmd]
    return {"action": "go", "command": cmd, "url": url_for(endpoint, **kwargs), "text": text, "confident": confident}


def _num(value, lo, hi):
    try:
        d = Decimal(str(value).replace(" ", "").replace(",", "."))
        if not d.is_finite() or not (lo <= d <= hi):
            return None
    except (InvalidOperation, ValueError):
        return None
    return format(d.normalize(), "f")


def calc_fields(text: str) -> dict:
    """Numbers for the calculator from a spoken sentence ("material ellik ming, uch soat, soatiga yigirma ming").
    Returns only the fields that were said; the person checks them and presses the button themselves."""
    text = clean_text(text, max_len=TEXT_MAX)
    if not text:
        return {}
    props = {k: {"type": "number"} for k in CALC_FIELDS}
    raw = _gemini([{"text": (
        f"Foydalanuvchi narx kalkulyatoriga shunday dedi: «{text}». Faqat aytilgan raqamlarni ajratib JSON qaytar "
        "(so'zda aytilgan raqamlarni songa aylantir, «ming» = 1000, «million» = 1000000): "
        "material_cost — bitta mahsulotga material narxi, so'm; hours_per_item — bitta mahsulotga ish vaqti, soat; "
        "hourly_rate — bir soat mehnat bahosi, so'm; monthly_overhead — oylik qo'shimcha xarajat, so'm; "
        "items_per_month — oyiga nechta mahsulot; margin_percent — foyda foizi. Aytilmaganini qo'shma.")}],
        schema={"type": "object", "properties": props}, max_tokens=200)
    try:
        data = json.loads(raw)
    except ValueError:
        return {}
    limits = {"material_cost": (0, 100_000_000), "hours_per_item": (0, 500), "hourly_rate": (0, 10_000_000),
              "monthly_overhead": (0, 1_000_000_000), "items_per_month": (1, 100_000), "margin_percent": (0, 500)}
    out = {}
    for k, (lo, hi) in limits.items():
        if k in data:
            v = _num(data[k], lo, hi)
            if v is not None:
                out[k] = str(int(Decimal(v))) if k == "items_per_month" else v
    return out


# ---------------------------------------------------------------- reading aloud (Azure, optional)

_TTS_CACHE: "OrderedDict[str, bytes]" = OrderedDict()
TTS_CACHE_ITEMS = 40
TTS_MAX_CHARS = 2500


def _ssml(text: str, voice: str, lang: str) -> str:
    from xml.sax.saxutils import escape
    return (f"<speak version='1.0' xml:lang='{lang}'><voice name='{voice}'>{escape(text)}</voice></speak>")


def speak(text: str, lang: str = "uz") -> bytes:
    """MP3 audio of the text from Azure's neural voice. Cached in memory (Render has no lasting disk)."""
    if tts_provider() != "azure":
        raise VoiceError("not_configured")
    text = clean_text(text, max_len=TTS_MAX_CHARS)
    if not text:
        raise ValidationError({"text": "err.voice_text"})
    voice, xml_lang = ((os.environ.get("AZURE_SPEECH_VOICE_UZ", "uz-UZ-MadinaNeural"), "uz-UZ") if lang != "ru"
                       else (os.environ.get("AZURE_SPEECH_VOICE_RU", "ru-RU-SvetlanaNeural"), "ru-RU"))
    key = hashlib.sha256(f"{voice}|{text}".encode()).hexdigest()
    if key in _TTS_CACHE:
        _TTS_CACHE.move_to_end(key)
        return _TTS_CACHE[key]
    region = re.sub(r"[^a-z0-9]", "", os.environ["AZURE_SPEECH_REGION"].lower())
    try:
        resp = requests.post(
            f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
            data=_ssml(text, voice, xml_lang).encode(), timeout=REQUEST_TIMEOUT,
            headers={"Ocp-Apim-Subscription-Key": os.environ["AZURE_SPEECH_KEY"],
                     "Content-Type": "application/ssml+xml",
                     "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3", "User-Agent": "women-uz"})
    except (requests.Timeout, requests.ConnectionError):
        raise VoiceError("unavailable") from None
    if not resp.ok or not resp.content:
        logger.warning("Azure TTS failed: HTTP %s", resp.status_code)
        raise VoiceError("unavailable")
    _TTS_CACHE[key] = resp.content
    while len(_TTS_CACHE) > TTS_CACHE_ITEMS:
        _TTS_CACHE.popitem(last=False)
    return resp.content


NUMBER_WORDS = ("ming", "million", "som", "soat", "foiz", "dona", "bir ", "ikki", "uch", "tort", "besh", "olti",
                "yetti", "sakkiz", "toqqiz", "on ", "yigirma", "ottiz", "qirq", "ellik", "oltmish", "yetmish",
                "sakson", "toqson", "yuz", "material", "xarajat")


def handle(text: str, page: str, url_for) -> dict:
    """What to do with one spoken sentence on the given page."""
    text = clean_text(text, max_len=TEXT_MAX)
    simple = simplify(text)
    on_calc = (page or "").startswith("/kalkulyator")
    wants_calc = " hisobla" in simple
    if on_calc and (re.search(r"\d", simple) or any(w in simple for w in NUMBER_WORDS)):
        try:
            fields = calc_fields(text) if stt_available() else {}
        except VoiceError:
            fields = {}
        if fields:
            return {"action": "calc_fill", "fields": fields, "submit": wants_calc, "text": text}
    if on_calc and wants_calc:
        return {"action": "calc_submit", "text": text}
    return intent(text, url_for)
