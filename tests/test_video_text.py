import html

from sqlalchemy import select

from app.extensions import db
from app.models import Craft, Lesson
from app.services import video_text as vt

from .conftest import login

GOOD = """Videoda bisserdan bilakuzuk yasaladi.

**Kerakli narsalar:**
- bisser
- rezinka ip

Qadamlar:
1. Rezinkani kesing.
2. Munchoqlarni tering."""


def lesson(status="approved", yt="abcdefghijk"):
    craft = db.session.scalar(select(Craft).where(Craft.slug == "handmade"))
    if craft is None:
        craft = Craft(slug="handmade", name="Handmade va bisser", description="x", position=1)
        db.session.add(craft)
        db.session.commit()
    item = Lesson(craft_id=craft.id, title="Birinchi bilakuzuk", theory="Nazariya matni", task="Topshiriq",
                  youtube_id=yt, status=status)
    db.session.add(item)
    db.session.commit()
    return item


def text(resp):
    return html.unescape(resp.get_data(as_text=True))


def test_clean_strips_markdown_and_unifies_bullets():
    out = vt.clean(GOOD)
    assert "**" not in out and "• bisser" in out and "• Rezinkani kesing." in out


def test_generate_shows_ai_text_at_once_with_note_and_report(client, app):
    item = lesson()
    page = text(client.get(f"/akademiya/handmade/dars/{item.id}"))
    assert "Videoni o'qing" in page and "subtitrni (CC) yoqing" in page
    assert vt.generate(item, ask=lambda vid: vt.clean(GOOD)) is True
    assert item.video_text_status == "ai" and item.video_text_video == "abcdefghijk"
    page = text(client.get(f"/akademiya/handmade/dars/{item.id}"))
    assert "Munchoqlarni tering." in page and "<li>bisser</li>" in page
    assert "sun'iy intellekt videoga qarab yozgan" in page and "Xato topdingizmi?" in page
    client.post(f"/akademiya/handmade/dars/{item.id}/matn-xato")
    assert db.session.get(Lesson, item.id).video_text_reports == 1


def test_failed_generation_and_changed_video(client, app):
    item = lesson()
    assert vt.generate(item, ask=lambda vid: None) is False
    assert item.video_text_status == "failed" and vt.needs_text(item)
    vt.generate(item, ask=lambda vid: vt.clean(GOOD))
    assert not vt.needs_text(item)
    item.youtube_id = "zzzzzzzzzzz"  # a new video makes the old text stale: it is hidden until redrafted
    db.session.commit()
    assert vt.needs_text(item)
    assert "Munchoqlarni" not in text(client.get(f"/akademiya/handmade/dars/{item.id}"))


def test_admin_edit_approve_keeps_text_from_redraft(client, admin):
    item = lesson()
    vt.generate(item, ask=lambda vid: vt.clean(GOOD))
    login(client, phone="909998877")
    client.post(f"/admin/kontent/{item.id}/matn", data={"action": "approve", "video_text": GOOD + "\n• Tugunni yashiring."})
    item = db.session.get(Lesson, item.id)
    assert item.video_text_status == "approved" and "Tugunni yashiring" in item.video_text
    assert vt.generate(item, ask=lambda vid: "boshqa matn " * 10) is False  # approved text is not overwritten
    page = text(client.get(f"/akademiya/handmade/dars/{item.id}"))
    assert "Tugunni yashiring" in page and "sun'iy intellekt videoga qarab yozgan" not in page


def test_only_admin_edits_text(client, user):
    item = lesson()
    login(client)
    assert client.post(f"/admin/kontent/{item.id}/matn", data={"action": "approve", "video_text": GOOD}).status_code in (302, 403)
    assert db.session.get(Lesson, item.id).video_text_status == "none"


def test_backfill_is_limited_and_paced(app):
    a, b, c = lesson(), lesson(yt="bbbbbbbbbbb"), lesson(status="unchecked", yt="ccccccccccc")
    sleeps = []
    r = vt.backfill(limit=1, pause=3, ask=lambda vid: vt.clean(GOOD), sleep=sleeps.append)
    assert r == {"done": 1, "failed": 0, "left": 1} and sleeps == []
    r = vt.backfill(limit=5, pause=3, ask=lambda vid: vt.clean(GOOD), sleep=sleeps.append)
    assert r["done"] == 1 and r["left"] == 0
    assert db.session.get(Lesson, c.id).video_text_status == "none"  # unchecked lessons are skipped
    assert vt.stats()["ai"] == 2


def test_no_key_means_no_request(app, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert vt.ask_gemini("abcdefghijk") is None and not vt.available()


def test_ask_gemini_sends_youtube_link(monkeypatch):
    sent = {}

    class Resp:
        status_code, ok = 200, True

        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": GOOD}]}}]}

    def fake_post(url, json, timeout, headers):
        sent.update(url=url, body=json, headers=headers)
        return Resp()

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(vt.requests, "post", fake_post)
    out = vt.ask_gemini("abcdefghijk")
    assert out.startswith("Videoda bisserdan") and "**" not in out
    part = sent["body"]["contents"][0]["parts"][0]
    assert part == {"file_data": {"file_uri": "https://www.youtube.com/watch?v=abcdefghijk"}}
    assert sent["headers"]["x-goog-api-key"] == "test-key"
