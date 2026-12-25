""""Videoni o'qing": a step-by-step text of each lesson video for viewers who cannot hear it.

The text is drafted by Gemini from the public YouTube link (Gemini's official video-understanding input;
the video is not downloaded here). A draft is shown at once with a clear "AI wrote this, approximate" note
and a "report a mistake" button; an admin can edit and approve it, which removes the note.
Without GEMINI_API_KEY nothing is generated and the lesson simply shows the captions hint.
"""
import logging
import os
import re
import threading
import time

import requests
from sqlalchemy import select

from ..extensions import db
from ..models import Lesson
from . import ValidationError

logger = logging.getLogger(__name__)

STATUSES = ("none", "ai", "approved", "failed")
MAX_CHARS = 6000
REQUEST_TIMEOUT = 120
RETRY_NEXT_MODEL = {400, 404, 429, 500, 503}

PROMPT = """Sen hunar darslari uchun yordamchisan. Bu YouTube videoni ko'r va eshitmaydigan ayol uchun
o'zbek tilida (lotin yozuvida) qadam-baqadam matnli bayon yoz.

Qoidalar:
- Faqat videoda haqiqatda ko'rsatilgan yoki aytilgan narsalarni yoz. O'ylab topma, taxmin qilma.
- Avval bitta qatorda videoda nima yasalishi.
- Keyin "Kerakli narsalar:" va har biri "• " bilan boshlanadigan qatorlarda asbob va materiallar (videoda ko'ringanlari).
- Keyin "Qadamlar:" va har bir qadam "• " bilan, qisqa va oddiy so'zlar bilan, video tartibida.
- Muhim maslahat yoki ogohlantirish aytilgan bo'lsa — oxirida "Maslahat:" qatori.
- 25 ta qadamdan oshmasin. Raqamlar va o'lchamlarni videoda aytilgandek yoz.
- Agar videoni ko'ra olmasang yoki u dars emas bo'lsa, faqat "VIDEO_NOT_AVAILABLE" deb yoz."""


def _models() -> list[str]:
    # video input needs a full Flash model; the lite model is only the last fallback
    first = os.environ.get("GEMINI_VIDEO_MODEL", "gemini-flash-latest")
    fallbacks = os.environ.get("GEMINI_VIDEO_FALLBACK_MODELS", "gemini-2.5-flash,gemini-flash-lite-latest")
    return list(dict.fromkeys([first] + [m.strip() for m in fallbacks.split(",") if m.strip()]))


def available() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY"))


def clean(text: str) -> str:
    """Plain text only: strip markdown marks the model may add, unify bullets, cap the length."""
    lines = []
    for raw in (text or "").replace("\r", "").split("\n"):
        line = raw.strip()
        line = re.sub(r"^#+\s*", "", line)
        line = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
        line = re.sub(r"^(\*|-|\d+[.)])\s+", "• ", line)
        lines.append(line)
    out = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    return out[:MAX_CHARS]


def ask_gemini(youtube_id: str) -> str | None:
    """Text for one video, or None if Gemini could not do it."""
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key or not re.fullmatch(r"[A-Za-z0-9_-]{11}", youtube_id or ""):
        return None
    body = {
        "contents": [{"role": "user", "parts": [
            {"file_data": {"file_uri": f"https://www.youtube.com/watch?v={youtube_id}"}},
            {"text": PROMPT},
        ]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 3000},
    }
    for model in _models():
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            resp = requests.post(url, json=body, timeout=REQUEST_TIMEOUT, headers={"x-goog-api-key": key})
        except (requests.Timeout, requests.ConnectionError) as exc:
            logger.warning("Video text: model %s did not answer: %s", model, type(exc).__name__)
            continue
        if resp.status_code in RETRY_NEXT_MODEL:
            logger.warning("Video text: model %s returned HTTP %s", model, resp.status_code)
            continue
        if not resp.ok:
            logger.warning("Video text failed: HTTP %s", resp.status_code)
            return None
        try:
            parts = resp.json()["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts)
        except (KeyError, IndexError, TypeError, ValueError):
            continue
        if "VIDEO_NOT_AVAILABLE" in text or len(text.strip()) < 40:
            return None
        return clean(text)
    return None


def generate(lesson: Lesson, ask=ask_gemini) -> bool:
    """Draft the text for one lesson. An admin-approved text for the same video is never overwritten."""
    if not lesson.youtube_id:
        return False
    if lesson.video_text_status == "approved" and lesson.video_text_video == lesson.youtube_id:
        return False
    text = ask(lesson.youtube_id)
    if text:
        lesson.video_text, lesson.video_text_status = text, "ai"
        lesson.video_text_reports = 0
    else:
        lesson.video_text_status = "failed"
    lesson.video_text_video = lesson.youtube_id
    db.session.commit()
    return bool(text)


def needs_text(lesson: Lesson) -> bool:
    return bool(lesson.youtube_id) and (lesson.video_text_video != lesson.youtube_id
                                        or lesson.video_text_status in ("none", "failed"))


def generate_later(app, lesson_id: int) -> None:
    """Draft in a background thread right after a lesson is approved or its video changes."""
    if not app.config.get("VIDEO_TEXT_AUTO", True) or not available():
        return

    def run():
        with app.app_context():
            lesson = db.session.get(Lesson, lesson_id)
            if lesson is not None and needs_text(lesson):
                try:
                    generate(lesson)
                except Exception:  # noqa: BLE001 - a background draft must never break anything
                    logger.exception("Video text: background draft failed for lesson %s", lesson_id)
                    db.session.rollback()
            db.session.remove()

    threading.Thread(target=run, name=f"video-text-{lesson_id}", daemon=True).start()


def backfill(limit: int = 20, pause: float = 6.0, ask=ask_gemini, sleep=time.sleep) -> dict[str, int]:
    """Draft texts for approved lessons that have none, slowly, to stay inside the free limits."""
    lessons = [lesson for lesson in db.session.scalars(
        select(Lesson).where(Lesson.status == "approved", Lesson.youtube_id.is_not(None)).order_by(Lesson.id))
        if needs_text(lesson)][:max(0, limit)]
    done = failed = 0
    for i, lesson in enumerate(lessons):
        if i:
            sleep(pause)
        if generate(lesson, ask=ask):
            done += 1
        else:
            failed += 1
    return {"done": done, "failed": failed, "left": max(0, len([1 for l in db.session.scalars(
        select(Lesson).where(Lesson.status == "approved", Lesson.youtube_id.is_not(None))) if needs_text(l)]))}


def save_by_admin(lesson: Lesson, text: str, approve: bool) -> None:
    text = clean(text)
    if approve and len(text) < 40:
        raise ValidationError({"video_text": "err.video_text_short"})
    lesson.video_text = text or None
    lesson.video_text_status = ("approved" if approve else "ai") if text else "none"
    lesson.video_text_video = lesson.youtube_id
    if approve:
        lesson.video_text_reports = 0
    db.session.commit()


def report(lesson: Lesson) -> None:
    if lesson.video_text_status == "ai":
        lesson.video_text_reports = min((lesson.video_text_reports or 0) + 1, 9999)
        db.session.commit()


def stats() -> dict[str, int]:
    lessons = db.session.scalars(select(Lesson).where(Lesson.status == "approved", Lesson.youtube_id.is_not(None))).all()
    out = {s: 0 for s in STATUSES}
    for lesson in lessons:
        status = lesson.video_text_status if lesson.video_text_video == lesson.youtube_id else "none"
        out[status] = out.get(status, 0) + 1
    out["total"] = len(lessons)
    return out
