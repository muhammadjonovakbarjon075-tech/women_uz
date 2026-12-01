"""YouTube Data API v3 orqali parvarish mavzulari bo'yicha HAQIQIY eng ko'p ko'rilgan videolar.
Raqamlar (ko'rishlar, layklar) to'g'ridan-to'g'ri YouTube'dan keladi — hech narsa o'ylab topilmaydi.
Kalit: YOUTUBE_API_KEY (Google Cloud Console -> YouTube Data API v3).

"Foydalilik": layk/ko'rish nisbati × log10(ko'rishlar)."""
import math
import re
from urllib.parse import parse_qs, urlparse

import requests

TOPICS = {
    "thick": {"label": "Soch qalinlashtirish", "queries": ["маска для густоты волос", "hair thickening routine at home"]},
    "growth": {"label": "Soch o'sishi", "queries": ["быстрый рост волос маска", "hair growth tips scalp care"]},
    "lashes": {"label": "Kiprik va qosh", "queries": ["рост ресниц в домашних условиях", "grow longer eyelashes naturally"]},
    "masks": {"label": "Uy maskalari", "queries": ["домашняя маска для волос", "diy hair mask for damaged hair"]},
}
API = "https://www.googleapis.com/youtube/v3"


def usefulness(v):
    views = v.get("views")
    if not views:
        return 0
    return (v.get("likes") or 0) / views * math.log10(views + 1)


def _get(path, params, key):
    # Kalitni sarlavhada yuboramiz (URL'da emas) — loglarga tushib qolmaydi
    r = requests.get(f"{API}/{path}", params=params, headers={"X-Goog-Api-Key": key}, timeout=15)
    data = r.json()
    if not r.ok:
        raise RuntimeError((data.get("error") or {}).get("message") or f"YouTube API: {r.status_code}")
    return data


def _int_or_none(v):
    return int(v) if v is not None else None


def fetch_topic(topic, key, limit=8):
    t = TOPICS.get(topic)
    if not t:
        raise ValueError("Noma'lum mavzu")
    ids = []
    for q in t["queries"]:
        r = _get("search", {"part": "id", "q": q, "type": "video", "order": "viewCount", "maxResults": 20,
                            "safeSearch": "strict", "videoDuration": "medium"}, key)
        for it in r.get("items") or []:
            vid = (it.get("id") or {}).get("videoId")
            if vid and vid not in ids:
                ids.append(vid)
    if not ids:
        return []
    r = _get("videos", {"part": "snippet,statistics", "id": ",".join(ids[:50])}, key)
    out = []
    for v in r.get("items") or []:
        st = v.get("statistics") or {}
        item = {
            "topic": topic, "youtube_id": v["id"], "title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"],
            "published_at": v["snippet"].get("publishedAt"), "views": int(st.get("viewCount") or 0),
            "likes": _int_or_none(st.get("likeCount")), "comments": _int_or_none(st.get("commentCount")), "source": "api",
        }
        if item["likes"] is not None and item["views"] > 10_000:  # layklari yashirilganlarni chiqarib tashlaymiz
            out.append(item)
    out.sort(key=usefulness, reverse=True)
    return out[:limit]


def parse_youtube_id(value):
    s = str(value or "").strip()
    if re.fullmatch(r"[\w-]{11}", s):
        return s
    try:
        u = urlparse(s)
    except ValueError:
        return None
    if not u.scheme or not u.netloc:
        return None
    if u.hostname and u.hostname.endswith("youtu.be"):
        return u.path[1:12] or None
    v = parse_qs(u.query).get("v")
    if v and v[0]:
        return v[0][:11]
    m = re.search(r"/(shorts|embed|live)/([\w-]{11})", u.path)
    return m.group(2) if m else None


def fetch_video_stats(id_, key):
    r = _get("videos", {"part": "snippet,statistics", "id": id_}, key)
    items = r.get("items") or []
    if not items:
        return None
    v = items[0]
    st = v.get("statistics") or {}
    return {
        "title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"], "published_at": v["snippet"].get("publishedAt"),
        "views": int(st.get("viewCount") or 0), "likes": _int_or_none(st.get("likeCount")), "comments": _int_or_none(st.get("commentCount")),
    }
