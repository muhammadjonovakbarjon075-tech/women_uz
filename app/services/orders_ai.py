"""Buyurtma tavsifini aniqroq yozishga yordam: Gemini draft only, the author edits it before posting."""
import os

import requests

from . import ValidationError, clean_text

REQUEST_TIMEOUT = 30
RETRY_NEXT_MODEL = {400, 404, 429, 500, 503}
PROMPT = """Buyurtmachi ayol uydan bajariladigan ish uchun e'lon yozmoqda. Kategoriya: {category}. Sarlavha: «{title}».
Uning matni: «{text}».
Shu matnni usta tushunadigan aniq buyurtma tavsifiga aylantir (o'zbek tilida, lotin yozuvida, 4–8 qisqa qator):
nima kerak, o'lcham/miqdor, material kimdan, rang yoki namunaviy uslub, muddat va topshirish usuli.
Matnda yo'q ma'lumotni o'ylab topma — o'rniga «[aniqlang: ...]» deb yoz. Telefon, karta raqami yoki to'lov shartini yozma.
Faqat tavsif matnini qaytar."""


def available() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY"))


def improve(title: str, text: str, category: str) -> str:
    title, text = clean_text(title, max_len=120), (text or "").strip()[:2000]
    if len(text) < 5:
        raise ValidationError({"description": "err.description"})
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        raise ValidationError({"description": "err.ai_unavailable"})
    first = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest")
    fallbacks = os.environ.get("GEMINI_FALLBACK_MODELS", "gemini-flash-latest,gemini-2.5-flash")
    body = {"contents": [{"role": "user", "parts": [{"text": PROMPT.format(category=clean_text(category, max_len=30),
                                                                             title=title, text=text)}]}],
            "generationConfig": {"temperature": 0.3, "maxOutputTokens": 600}}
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
            out = "".join(p.get("text", "") for p in resp.json()["candidates"][0]["content"]["parts"]).strip()
        except (KeyError, IndexError, TypeError, ValueError):
            continue
        if out:
            return out.replace("**", "")[:3000]
    raise ValidationError({"description": "err.ai_unavailable"})
