"""Academy: courses, lessons, quizzes, progress, certificates and content review."""
import csv
import io
import secrets
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import (
    LESSON_LEVELS, VIDEO_LANGS, Certificate, Craft, Lesson, LessonProgress, QuizQuestion, User,
)
from . import ValidationError, clean_text
from . import youtube
from .youtube import parse_youtube_id

PASS_RATIO = 2 / 3  # at least 2 of 3 answers correct


# ---------------------------------------------------------------- reading

def list_crafts():
    return db.session.scalars(select(Craft).order_by(Craft.position, Craft.id)).all()


def guide_info(craft_or_slug) -> dict | None:
    """Mentor guides (not crafts) are shown separately: returns {"mentors": [...]} or None for a craft."""
    from ..content import ALL_COURSES

    slug = getattr(craft_or_slug, "slug", craft_or_slug)
    for course in ALL_COURSES:
        if course.CRAFT["slug"] == slug and getattr(course, "GUIDE", False):
            return {"mentors": list(getattr(course, "MENTORS", []))}
    return None


def get_craft(slug: str) -> Craft | None:
    return db.session.scalar(select(Craft).where(Craft.slug == slug))


def approved_lessons(craft: Craft) -> list[Lesson]:
    return db.session.scalars(
        select(Lesson).where(Lesson.craft_id == craft.id, Lesson.status == "approved")
        .order_by(Lesson.position, Lesson.id)
    ).all()


def completed_ids(user: User | None, lessons) -> set[int]:
    if user is None or not getattr(user, "is_authenticated", False) or not lessons:
        return set()
    ids = [lesson.id for lesson in lessons]
    return set(db.session.scalars(
        select(LessonProgress.lesson_id).where(
            LessonProgress.user_id == user.id, LessonProgress.lesson_id.in_(ids))
    ).all())


def next_lesson(lessons, done: set[int]) -> Lesson | None:
    return next((lesson for lesson in lessons if lesson.id not in done), None)


# ---------------------------------------------------------------- quiz & progress

def grade_quiz(lesson: Lesson, answers: dict) -> tuple[int, int, dict[int, bool]]:
    """answers: {question_id(str|int): option_index(str|int)}. Returns (score, total, per-question result)."""
    results: dict[int, bool] = {}
    for q in lesson.questions:
        raw = answers.get(str(q.id), answers.get(q.id))
        try:
            results[q.id] = int(raw) == q.correct
        except (TypeError, ValueError):
            results[q.id] = False
    score = sum(results.values())
    return score, len(lesson.questions), results


def passed(score: int, total: int) -> bool:
    return total == 0 or score / total >= PASS_RATIO - 1e-9


def record_completion(user: User, lesson: Lesson, score: int, total: int) -> LessonProgress:
    row = db.session.scalar(select(LessonProgress).where(
        LessonProgress.user_id == user.id, LessonProgress.lesson_id == lesson.id))
    if row is None:
        row = LessonProgress(user_id=user.id, lesson_id=lesson.id, score=score, total=total)
        db.session.add(row)
    else:
        row.score = max(row.score, score)
        row.total = total
    db.session.commit()
    return row


# ---------------------------------------------------------------- certificates

def certificate_for(user: User, craft: Craft) -> Certificate | None:
    return db.session.scalar(select(Certificate).where(
        Certificate.user_id == user.id, Certificate.craft_id == craft.id))


def issue_certificate(user: User, craft: Craft) -> Certificate:
    """Issue once all approved lessons of the craft are completed."""
    lessons = approved_lessons(craft)
    if not lessons or len(completed_ids(user, lessons)) < len(lessons):
        raise ValidationError({"certificate": "err.cert_incomplete"})
    existing = certificate_for(user, craft)
    if existing:
        return existing
    cert = Certificate(code=secrets.token_hex(5).upper(), user_id=user.id, craft_id=craft.id,
                       lessons_count=len(lessons))
    db.session.add(cert)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return certificate_for(user, craft)
    return cert


def get_certificate(code: str) -> Certificate | None:
    return db.session.scalar(select(Certificate).where(Certificate.code == (code or "").upper()))


# ---------------------------------------------------------------- supplies link

# ---------------------------------------------------------------- lesson editing (usta + admin)

def _parse_quiz(form) -> tuple[list[tuple[str, list[str], int]], dict[str, str]]:
    """Form fields q{i}_text, q{i}_opt{j}, q{i}_correct for i in 0..2, j in 0..2."""
    questions, errors = [], {}
    for i in range(3):
        text = clean_text(form.get(f"q{i}_text"), max_len=300)
        options = [clean_text(form.get(f"q{i}_opt{j}"), max_len=150) for j in range(3)]
        options = [o for o in options if o]
        try:
            correct = int(form.get(f"q{i}_correct", ""))
        except ValueError:
            correct = -1
        if not (5 <= len(text) <= 300) or len(options) < 2 or not (0 <= correct < len(options)) \
                or any(len(o) > 150 for o in options):
            errors[f"q{i}"] = "err.quiz_question"
        else:
            questions.append((text, options, correct))
    return questions, errors


def save_lesson(author: User, form, lesson: Lesson | None = None, *, verify_video=None) -> Lesson:
    """Create or update a lesson. Any save puts it (back) into review."""
    errors: dict[str, str] = {}
    craft = get_craft(form.get("craft", "")) if lesson is None else lesson.craft
    if craft is None:
        errors["craft"] = "err.craft"
    title = clean_text(form.get("title"), max_len=140)
    theory = (form.get("theory") or "").strip()
    task = (form.get("task") or "").strip()
    level = form.get("level")
    video_id = parse_youtube_id(form.get("video"))
    video_lang = form.get("video_lang")

    if not (5 <= len(title) <= 140):
        errors["title"] = "err.lesson_title"
    if not (50 <= len(theory) <= 6000):
        errors["theory"] = "err.lesson_theory"
    if not (10 <= len(task) <= 2000):
        errors["task"] = "err.lesson_task"
    if level not in LESSON_LEVELS:
        errors["level"] = "err.level"
    if video_lang not in VIDEO_LANGS:
        errors["video_lang"] = "err.video_lang"
    if not video_id:
        errors["video"] = "err.youtube"
    questions, quiz_errors = _parse_quiz(form)
    errors.update(quiz_errors)

    verify_video = verify_video or youtube.check_video
    check = None
    if video_id and "video" not in errors:
        check = verify_video(video_id)
        if check.status == "missing":
            errors["video"] = "err.youtube_missing"
    if errors:
        raise ValidationError(errors)

    if lesson is None:
        max_pos = db.session.scalar(select(func.max(Lesson.position)).where(Lesson.craft_id == craft.id)) or 0
        lesson = Lesson(craft=craft, author=author, position=max_pos + 1)
        db.session.add(lesson)
    lesson.title, lesson.theory, lesson.task, lesson.level = title, theory, task, level
    if lesson.youtube_id != video_id or check and check.status == "ok":
        lesson.youtube_id = video_id
        lesson.video_title = check.title if check and check.status == "ok" else None
        lesson.video_channel = check.channel if check and check.status == "ok" else None
        lesson.video_minutes = None
    lesson.video_lang = video_lang
    lesson.status = "unchecked"
    lesson.questions.clear()
    db.session.flush()
    for pos, (text, options, correct) in enumerate(questions):
        lesson.questions.append(QuizQuestion(position=pos, text=text, options=options, correct=correct))
    db.session.commit()
    return lesson


def lessons_by_author(user: User):
    return db.session.scalars(select(Lesson).where(Lesson.author_id == user.id)
                              .order_by(Lesson.updated_at.desc())).all()


# ---------------------------------------------------------------- review (admin)

def review_queue(status: str | None):
    stmt = select(Lesson).join(Craft).order_by(Craft.position, Lesson.position, Lesson.id)
    if status:
        stmt = stmt.where(Lesson.status == status)
    return db.session.scalars(stmt).all()


def review_counts() -> dict[str, int]:
    rows = db.session.execute(select(Lesson.status, func.count(Lesson.id)).group_by(Lesson.status)).all()
    return {status: count for status, count in rows}


def review_lesson(lesson: Lesson, action: str, *, note: str | None = None, new_video: str | None = None,
                  minutes: str | None = None, video_lang: str | None = None, verify_video=None) -> None:
    note = (note or "").strip()[:2000] or None
    if video_lang:
        if video_lang not in VIDEO_LANGS:
            raise ValidationError({"video_lang": "err.video_lang"})
        lesson.video_lang = video_lang
    if minutes not in (None, ""):
        try:
            value = int(minutes)
            if not (1 <= value <= 600):
                raise ValueError
            lesson.video_minutes = value
        except ValueError:
            raise ValidationError({"minutes": "err.minutes"}) from None

    if action == "approve":
        if not lesson.youtube_id:
            raise ValidationError({"action": "err.youtube"})
        lesson.status = "approved"
    elif action == "reject":
        if not note:
            raise ValidationError({"note": "err.reject_note"})
        lesson.status = "rejected"
    elif action == "replace":
        verify_video = verify_video or youtube.check_video
        video_id = parse_youtube_id(new_video)
        if not video_id:
            raise ValidationError({"new_video": "err.youtube"})
        check = verify_video(video_id)
        if check.status == "missing":
            raise ValidationError({"new_video": "err.youtube_missing"})
        lesson.youtube_id = video_id
        lesson.video_title = check.title if check.status == "ok" else None
        lesson.video_channel = check.channel if check.status == "ok" else None
        lesson.video_minutes = None
        lesson.status = "unchecked"  # new video must be watched before approval
    elif action == "note":
        pass
    else:
        raise ValidationError({"action": "err.action"})

    lesson.review_note = note if note is not None or action != "note" else lesson.review_note
    lesson.reviewed_at = datetime.now(timezone.utc)
    db.session.commit()


def export_review_csv(lessons) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "kasb", "tartib", "daraja", "dars", "holat", "youtube_id", "havola", "video_nomi",
                     "kanal", "til", "daqiqa", "nega_tanlangan", "muallif", "izoh"])
    for lesson in lessons:
        writer.writerow([
            lesson.id, lesson.craft.name, lesson.position, lesson.level, lesson.title, lesson.status,
            lesson.youtube_id or "", f"https://www.youtube.com/watch?v={lesson.youtube_id}" if lesson.youtube_id else "",
            lesson.video_title or "", lesson.video_channel or "", lesson.video_lang or "",
            lesson.video_minutes or "", lesson.why_chosen or "",
            lesson.author.name if lesson.author else "Platforma", lesson.review_note or "",
        ])
    # BOM so Excel opens Uzbek text correctly
    return "﻿" + buf.getvalue()


def check_all_videos(*, verify_video=None) -> dict[str, int]:
    """Re-check every lesson's video. Dead videos send the lesson back to 'unchecked'."""
    verify_video = verify_video or youtube.check_video
    stats = {"ok": 0, "missing": 0, "error": 0}
    for lesson in db.session.scalars(select(Lesson).where(Lesson.youtube_id.is_not(None))).all():
        result = verify_video(lesson.youtube_id)
        stats[result.status] += 1
        if result.status == "missing" and lesson.status != "unchecked":
            lesson.status = "unchecked"
            stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            lesson.review_note = f"[{stamp}] Video ochilmadi (o'chirilgan yoki yopilgan). Boshqa video bilan almashtiring."
    db.session.commit()
    return stats


# ---------------------------------------------------------------- seed

def seed_academy() -> dict[str, int]:
    """Insert all built-in courses. Safe to run repeatedly: existing crafts and lessons (matched by title)
    are not duplicated. Built-in lessons are approved by the platform owner (see content.OWNER_APPROVED_ON):
    new ones are inserted as approved, and existing built-in lessons that were never reviewed are approved
    too. Lessons that were reviewed later (rejected, replaced, or demoted by check-videos) are left alone."""
    from ..content import ALL_COURSES, OWNER_APPROVAL_NOTE, OWNER_APPROVED_ON

    approved_at = datetime.fromisoformat(OWNER_APPROVED_ON).replace(tzinfo=timezone.utc)
    created = {"crafts": 0, "lessons": 0, "approved": 0}
    for pos, course in enumerate(ALL_COURSES):
        if get_craft(course.CRAFT["slug"]) is None:
            db.session.add(Craft(position=getattr(course, "POSITION", pos), **course.CRAFT))
            created["crafts"] += 1
    db.session.flush()

    for course in ALL_COURSES:
        craft = get_craft(course.CRAFT["slug"])
        existing = {lesson.title: lesson for lesson in craft.lessons}
        note = getattr(course, "APPROVAL_NOTE", OWNER_APPROVAL_NOTE)
        for pos, item in enumerate(course.LESSONS, start=1):
            lesson = existing.get(item["title"])
            if lesson is not None:
                if lesson.author_id is None and lesson.status == "unchecked" and not lesson.review_note:
                    lesson.status, lesson.review_note, lesson.reviewed_at = "approved", note, approved_at
                    created["approved"] += 1
                continue
            video = item["video"]
            lesson = Lesson(
                craft=craft, position=pos, level=item["level"], title=item["title"], theory=item["theory"],
                task=item["task"], youtube_id=video["id"], video_title=video["title"],
                video_channel=video["channel"], video_lang=video["lang"], why_chosen=video["why"],
                status="approved", review_note=item.get("approval_note", note), reviewed_at=approved_at,
            )
            for qpos, (text, options, correct) in enumerate(item["quiz"]):
                lesson.questions.append(QuizQuestion(position=qpos, text=text, options=options, correct=correct))
            db.session.add(lesson)
            created["lessons"] += 1
    db.session.commit()
    return created


# ---------------------------------------------------------------- supply links (where to buy materials)

def detect_platform(url: str) -> str:
    from urllib.parse import urlparse

    host = (urlparse(url).hostname or "").lower()
    if host in ("t.me", "telegram.me") or host.endswith(".t.me"):
        return "telegram"
    if host in ("instagram.com", "www.instagram.com", "instagr.am"):
        return "instagram"
    return "website"


def normalize_supply_url(raw: str) -> str | None:
    """Accept https links and handy shortcuts: '@kanal' -> Telegram, 'instagram.com/x' without scheme."""
    url = (raw or "").strip()
    if url.startswith("@") and 5 <= len(url) <= 33 and url[1:].replace("_", "").isalnum():
        url = "https://t.me/" + url[1:]
    elif url.startswith(("t.me/", "instagram.com/", "www.instagram.com/")):
        url = "https://" + url
    if not url.startswith("https://") or len(url) > 300 or any(c in url for c in ' "<>\n\r'):
        return None
    return url


def supply_links(craft: Craft):
    from ..models import SupplyLink

    return db.session.scalars(select(SupplyLink).where(SupplyLink.craft_id == craft.id)
                              .order_by(SupplyLink.position, SupplyLink.id)).all()


def add_supply_link(craft: Craft, form):
    from ..models import SupplyLink
    from .auth import REGIONS
    from .places import canonical_district

    url = normalize_supply_url(form.get("url"))
    title = clean_text(form.get("title"), max_len=120)
    region = form.get("region") or None
    note = clean_text(form.get("note"), max_len=200) or None
    errors = {}
    if url is None:
        errors["url"] = "err.supply_url"
    if not (2 <= len(title) <= 120):
        errors["title"] = "err.supply_title"
    if region and region not in REGIONS and region != "Butun O'zbekiston":
        errors["region"] = "err.region"
    district = None
    raw_district = clean_text(form.get("district"), max_len=80)
    if raw_district:
        district = canonical_district(region, raw_district) if region in REGIONS else None
        if district is None:
            errors["district"] = "err.district"
    if errors:
        raise ValidationError(errors)
    if db.session.scalar(select(SupplyLink.id).where(SupplyLink.craft_id == craft.id, SupplyLink.url == url)):
        raise ValidationError({"url": "err.supply_exists"})
    pos = (db.session.scalar(select(func.max(SupplyLink.position)).where(SupplyLink.craft_id == craft.id)) or 0) + 1
    link = SupplyLink(craft_id=craft.id, title=title, url=url, platform=detect_platform(url),
                      region=region, district=district, note=note, position=pos)
    db.session.add(link)
    db.session.commit()
    return link


def move_supply_link(link, direction: int) -> None:
    links = supply_links(link_craft(link))
    i = next(i for i, x in enumerate(links) if x.id == link.id)
    j = i + direction
    if 0 <= j < len(links):
        links[i], links[j] = links[j], links[i]
        for pos, x in enumerate(links):
            x.position = pos
        db.session.commit()


def link_craft(link) -> Craft:
    return db.session.get(Craft, link.craft_id)


# ---------------------------------------------------------------- craft cover photo (admin upload)

PHOTO_FORMATS = {"JPEG", "PNG", "WEBP"}
PHOTO_MAX_BYTES = 8 * 1024 * 1024
PHOTO_MAX_PIXELS = 40_000_000  # refuse "decompression bomb" images


def set_craft_photo(craft: Craft, upload, credit: str | None = None) -> None:
    """Validate an uploaded image, crop it to 3:2, re-encode as WebP (drops EXIF/GPS) and store it."""
    from io import BytesIO

    from PIL import Image, ImageOps, UnidentifiedImageError

    errors = {}
    data = upload.read(PHOTO_MAX_BYTES + 1) if upload else b""
    credit = (credit or "").strip()
    if not data:
        errors["photo"] = "err.photo_missing"
    elif len(data) > PHOTO_MAX_BYTES:
        errors["photo"] = "err.photo_big"
    if len(credit) > 200:
        errors["credit"] = "err.photo_credit"
    if not errors:
        try:
            Image.MAX_IMAGE_PIXELS = PHOTO_MAX_PIXELS
            probe = Image.open(BytesIO(data))
            fmt = probe.format
            probe.verify()
            if fmt not in PHOTO_FORMATS:
                raise UnidentifiedImageError(fmt)
            img = ImageOps.exif_transpose(Image.open(BytesIO(data))).convert("RGB")
            if img.width < 400 or img.height < 260:
                errors["photo"] = "err.photo_small"
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError):
            errors["photo"] = "err.photo_format"
    if errors:
        raise ValidationError(errors)
    out = BytesIO()
    ImageOps.fit(img, (720, 480), method=Image.LANCZOS).save(out, "WEBP", quality=80, method=6)
    craft.photo_webp = out.getvalue()
    craft.photo_credit = credit or None
    craft.photo_version = (craft.photo_version or 0) + 1
    db.session.commit()


def remove_craft_photo(craft: Craft) -> None:
    craft.photo_webp = None
    craft.photo_credit = None
    craft.photo_version = 0
    db.session.commit()
