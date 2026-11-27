"""Tiny JSON-based i18n. All user-facing strings live in app/translations/*.json."""
import json
from functools import lru_cache
from pathlib import Path

from flask import current_app, session

TRANSLATIONS_DIR = Path(__file__).parent / "translations"


@lru_cache(maxsize=None)
def _load(lang: str) -> dict[str, str]:
    path = TRANSLATIONS_DIR / f"{lang}.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def current_language() -> str:
    langs = current_app.config["LANGUAGES"]
    # Uzbek is primary: we only switch when the user explicitly picks a language.
    lang = session.get("lang")
    return lang if lang in langs else current_app.config["DEFAULT_LANGUAGE"]


def t(key: str, **kwargs) -> str:
    """Translate key into the current language; fall back to Uzbek, then to the key itself."""
    lang = current_language()
    text = _load(lang).get(key) or _load("uz").get(key) or key
    return text.format(**kwargs) if kwargs else text
