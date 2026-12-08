"""Salon qoidalari: xizmatlar, ish vaqti, bo'sh vaqtlarni hisoblash va portfolio fasonlari.

server/salon.js bilan bir xil — o'zgartirsangiz ikkalasini ham yangilang.
"""
import os
import re
import time
from datetime import date as _date, datetime, timedelta, timezone

SERVICES = [
    {"id": "color", "name": "Soch bo'yash", "duration": 120},
    {"id": "balayage", "name": "Balayage / airtouch", "duration": 180},
    {"id": "haircut", "name": "Soch kesish va turmak", "duration": 60},
    {"id": "brow_pmu", "name": "Qosh tatuaji (pudra, mikroblading)", "duration": 120},
    {"id": "brow_lami", "name": "Qosh laminatsiyasi", "duration": 60},
    {"id": "lips", "name": "Lab tatuaji", "duration": 120},
    {"id": "nails", "name": "Shellac manikyur", "duration": 90},
    {"id": "henna", "name": "Mehendi (xina)", "duration": 60},
]

STYLES = {
    "hair": ["full", "ombre", "balayage", "babylights", "contour"],
    "brow": ["natural", "arch", "straight", "fox", "bold", "soft", "powder", "micro", "combo", "lami"],
    "lip": ["matte", "satin", "gloss", "plump"],
    "nails": ["mono", "french", "ombre", "chrome", "cateye", "glitter", "marble", "moon", "foil"],
    "henna": ["classic", "arabic", "bridal", "fingers", "cuff", "geo", "minimal", "vine"],
}

HHMM = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def to_min(hhmm):
    h, m = str(hhmm).split(":")
    return int(h) * 60 + int(m)


def from_min(m):
    return f"{m // 60:02d}:{m % 60:02d}"


def work_hours(env=None):
    """Ish vaqti env'dan: WORK_START=09:00, WORK_END=20:00, SLOT_STEP=30 (daqiqa)."""
    env = os.environ if env is None else env
    start = env.get("WORK_START") if HHMM.match(env.get("WORK_START") or "") else "09:00"
    end = env.get("WORK_END") if HHMM.match(env.get("WORK_END") or "") else "20:00"
    try:
        step = int(env.get("SLOT_STEP") or 30)
    except ValueError:
        step = 30
    if step not in (15, 20, 30, 60):
        step = 30
    if to_min(end) <= to_min(start):
        start, end = "09:00", "20:00"
    return {"start": start, "end": end, "step": step}


def is_date(d):
    if not isinstance(d, str) or not DATE_RE.match(d):
        return False
    try:
        _date.fromisoformat(d)
        return True
    except ValueError:
        return False


def is_time(t):
    return isinstance(t, str) and bool(HHMM.match(t))


def tashkent_now(now_ms=None):
    """Toshkent vaqti (UTC+5): bugungi sana va hozirgi daqiqa."""
    ts = (now_ms if now_ms is not None else time.time() * 1000) / 1000
    d = datetime.fromtimestamp(ts, timezone.utc) + timedelta(hours=5)
    return {"date": d.strftime("%Y-%m-%d"), "minute": d.hour * 60 + d.minute}


def add_days(d, n):
    return (_date.fromisoformat(d) + timedelta(days=n)).isoformat()


def _dur(v):
    try:
        return max(15, int(float(v)))
    except (TypeError, ValueError):
        return 60


def day_slots(date, duration, busy, hours=None, now_ms=None):
    """Kunning barcha vaqtlari: [{time, free}] — xizmat to'liq sig'adi va hech kim bilan kesishmaydi."""
    hours = hours or work_hours()
    start, end, dur = to_min(hours["start"]), to_min(hours["end"]), _dur(duration)
    now = tashkent_now(now_ms)
    if date == now["date"]:
        min_start = now["minute"] + 30  # bugun: kamida 30 daqiqa oldin
    elif date < now["date"]:
        min_start = float("inf")
    else:
        min_start = -1
    ranges = []
    for b in busy:
        s = to_min(b["time"])
        ranges.append((s, s + _dur(b.get("duration"))))
    out = []
    t = start
    while t + dur <= end:
        clash = any(t < e and s < t + dur for s, e in ranges)
        out.append({"time": from_min(t), "free": not clash and t >= min_start})
        t += hours["step"]
    return out


def service_by_id(sid):
    return next((s for s in SERVICES if s["id"] == sid), None)
