"""YouTube helpers: parse IDs from links and check that a video still exists.

We never download or copy videos. Only the 11-character ID is stored and the
video is shown through YouTube's own iframe player.
"""
import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlparse

import requests

ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be", "www.youtu.be",
                 "youtube-nocookie.com", "www.youtube-nocookie.com"}
OEMBED_URL = "https://www.youtube.com/oembed"


def parse_youtube_id(value: str | None) -> str | None:
    """Accept a bare ID or common YouTube URL forms; return the 11-char ID or None."""
    value = (value or "").strip()
    if ID_RE.match(value):
        return value
    try:
        url = urlparse(value)
    except ValueError:
        return None
    if url.scheme not in ("http", "https") or url.hostname not in YOUTUBE_HOSTS:
        return None
    candidate = None
    if url.hostname.endswith("youtu.be"):
        candidate = url.path.lstrip("/").split("/")[0]
    elif url.path == "/watch":
        candidate = parse_qs(url.query).get("v", [None])[0]
    else:
        parts = [p for p in url.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in ("embed", "shorts", "live", "v"):
            candidate = parts[1]
    return candidate if candidate and ID_RE.match(candidate) else None


@dataclass
class VideoCheck:
    status: str          # "ok" | "missing" | "error"
    title: str | None = None
    channel: str | None = None


def check_video(video_id: str, *, timeout: float = 10.0) -> VideoCheck:
    """Ask YouTube oEmbed whether the video exists and may be embedded.

    "missing" = YouTube says not found / private / embedding disabled (401/403/404).
    "error"   = network problem; caller should NOT treat the video as dead.
    """
    try:
        resp = requests.get(
            OEMBED_URL,
            params={"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"},
            timeout=timeout,
        )
    except requests.RequestException:
        return VideoCheck("error")
    if resp.status_code in (401, 403, 404):
        return VideoCheck("missing")
    if resp.status_code != 200:
        return VideoCheck("error")
    try:
        data = resp.json()
    except ValueError:
        return VideoCheck("error")
    return VideoCheck("ok", title=str(data.get("title", ""))[:200], channel=str(data.get("author_name", ""))[:120])
