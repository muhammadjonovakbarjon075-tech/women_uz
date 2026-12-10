import html

import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import Certificate, Craft, Lesson, LessonProgress
from app.services import ValidationError
from app.services import academy as svc
from app.services import youtube
from app.services.youtube import VideoCheck, parse_youtube_id

from .conftest import login, make_user


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Tests never call YouTube. Default: every video 'exists'."""
    monkeypatch.setattr(youtube, "check_video", lambda vid, **kw: VideoCheck("ok", title="Test video", channel="Kanal"))


@pytest.fixture
def seeded(app):
    svc.seed_academy()
    return svc.get_craft("tikuvchilik")


def approve_all(craft):
    for lesson in craft.lessons:
        lesson.status = "approved"
    db.session.commit()


def answers_for(lesson, correct=True):
    return {str(q.id): str(q.correct if correct else (q.correct + 1) % len(q.options)) for q in lesson.questions}


# ---------------------------------------------------------------- youtube parsing

@pytest.mark.parametrize("raw,expected", [
    ("fVnH5MvEQsg", "fVnH5MvEQsg"),
    ("https://www.youtube.com/watch?v=fVnH5MvEQsg", "fVnH5MvEQsg"),
    ("https://youtu.be/fVnH5MvEQsg?t=10", "fVnH5MvEQsg"),
    ("https://www.youtube.com/shorts/fVnH5MvEQsg", "fVnH5MvEQsg"),
    ("https://m.youtube.com/watch?v=fVnH5MvEQsg&list=x", "fVnH5MvEQsg"),
    ("https://evil.com/watch?v=fVnH5MvEQsg", None),
    ("javascript:alert(1)", None),
    ("https://www.youtube.com/watch?v=short", None),
    ("", None),
])
def test_parse_youtube_id(raw, expected):
    assert parse_youtube_id(raw) == expected


# ---------------------------------------------------------------- seed & visibility

def test_seed_is_idempotent_and_owner_approved(seeded):
    assert len(seeded.lessons) == 18
    assert all(lesson.status == "approved" and "egasi" in lesson.review_note for lesson in seeded.lessons)
    assert all(len(lesson.questions) == 3 and lesson.youtube_id for lesson in seeded.lessons)
    again = svc.seed_academy()
    assert again == {"crafts": 0, "lessons": 0, "approved": 0}
    assert db.session.scalar(select(db.func.count(Craft.id))) == 12
    for slug, n in {"xattotlik": 10, "toquvchilik": 10, "gozallik-saloni": 10, "stilist": 8,
                    "handmade": 20, "pazandalik": 10, "smm": 10}.items():
        assert len(svc.get_craft(slug).lessons) == n
    assert len(svc.get_craft("epoksid-smola").lessons) == 12
    assert len(svc.get_craft("gips").lessons) == 10
    choco = svc.get_craft("chocoberry")
    assert len(choco.lessons) == 12 and all(lesson.status == "approved" for lesson in choco.lessons)
    assert all(len(lesson.questions) == 3 for lesson in choco.lessons)


def test_unchecked_lessons_hidden_from_users(client, seeded, user):
    first = seeded.lessons[0]
    first.status = "unchecked"
    db.session.commit()
    body = client.get("/akademiya/tikuvchilik").get_data(as_text=True)
    assert first.title not in body
    assert client.get(f"/akademiya/tikuvchilik/dars/{first.id}").status_code == 404
    login(client)
    assert client.get(f"/akademiya/tikuvchilik/dars/{first.id}").status_code == 404


def test_approved_lessons_visible(client, seeded):
    approve_all(seeded)
    body = html.unescape(client.get("/akademiya/tikuvchilik").get_data(as_text=True))
    assert seeded.lessons[0].title in body
    lesson_page = client.get(f"/akademiya/tikuvchilik/dars/{seeded.lessons[0].id}").get_data(as_text=True)
    assert seeded.lessons[0].youtube_id in lesson_page          # only the ID is used
    assert "i.ytimg.com" in lesson_page                         # light thumbnail facade


def test_lesson_from_other_craft_404(client, seeded):
    approve_all(seeded)
    assert client.get(f"/akademiya/smm/dars/{seeded.lessons[0].id}").status_code == 404


# ---------------------------------------------------------------- quiz, progress, certificate

def test_quiz_pass_records_progress(client, seeded, user):
    approve_all(seeded)
    lesson = seeded.lessons[0]
    login(client)
    resp = client.post(f"/akademiya/tikuvchilik/dars/{lesson.id}", data=answers_for(lesson))
    assert "Barakalla" in resp.get_data(as_text=True)
    assert db.session.scalar(select(LessonProgress).where(LessonProgress.lesson_id == lesson.id)) is not None


def test_quiz_fail_does_not_record(client, seeded, user):
    approve_all(seeded)
    lesson = seeded.lessons[0]
    login(client)
    resp = client.post(f"/akademiya/tikuvchilik/dars/{lesson.id}", data=answers_for(lesson, correct=False))
    assert "qaytadan urinib" in resp.get_data(as_text=True)
    assert db.session.scalar(select(LessonProgress)) is None


def test_quiz_requires_login(client, seeded):
    approve_all(seeded)
    lesson = seeded.lessons[0]
    resp = client.post(f"/akademiya/tikuvchilik/dars/{lesson.id}", data=answers_for(lesson))
    assert resp.status_code == 302 and "/kirish/" in resp.headers["Location"]


def test_grade_quiz_tolerates_garbage(seeded):
    lesson = seeded.lessons[0]
    score, total, _ = svc.grade_quiz(lesson, {str(lesson.questions[0].id): "abc"})
    assert (score, total) == (0, 3)


def test_continue_points_to_next_lesson(client, seeded, user):
    approve_all(seeded)
    login(client)
    first, second = seeded.lessons[0], seeded.lessons[1]
    client.post(f"/akademiya/tikuvchilik/dars/{first.id}", data=answers_for(first))
    body = html.unescape(client.get("/akademiya/tikuvchilik").get_data(as_text=True))
    assert f"Davom ettirish: {second.title}" in body


def test_certificate_only_after_all_lessons(client, seeded, user):
    approve_all(seeded)
    login(client)
    resp = client.post("/akademiya/tikuvchilik/sertifikat")
    assert resp.status_code == 302
    assert db.session.scalar(select(Certificate)) is None

    for lesson in seeded.lessons:
        client.post(f"/akademiya/tikuvchilik/dars/{lesson.id}", data=answers_for(lesson))
    resp = client.post("/akademiya/tikuvchilik/sertifikat")
    cert = db.session.scalar(select(Certificate))
    assert cert is not None and cert.lessons_count == 18
    assert resp.headers["Location"].endswith(f"/akademiya/sertifikat/{cert.code}")

    # public verification page + PDF
    page = client.get(f"/akademiya/sertifikat/{cert.code}").get_data(as_text=True)
    assert "Malika" in page and "diplom" in page
    pdf = client.get(f"/akademiya/sertifikat/{cert.code}.pdf")
    assert pdf.status_code == 200 and pdf.mimetype == "application/pdf"
    assert pdf.data.startswith(b"%PDF")
    # second request does not create another certificate
    client.post("/akademiya/tikuvchilik/sertifikat")
    assert db.session.scalar(select(db.func.count(Certificate.id))) == 1


def test_certificate_pdf_handles_cyrillic_and_okina(app, seeded):
    from app.services.certificate_pdf import render_certificate

    u = make_user(phone="+998935550000", name="Ozodaxon Gʻaniyeva Қодирова")
    cert = Certificate(code="ABC123", user_id=u.id, craft_id=seeded.id, lessons_count=18)
    db.session.add(cert)
    db.session.commit()
    assert render_certificate(cert, "https://example.org/x").startswith(b"%PDF")


def test_every_craft_has_its_own_certificate_medallion():
    from app.content import ALL_COURSES
    from app.services.certificate_pdf import ICONS, craft_icon

    slugs = [course.CRAFT["slug"] for course in ALL_COURSES]
    assert slugs
    for slug in slugs:
        assert craft_icon(slug) == ICONS / f"{slug}.png", slug
    assert craft_icon("yangi-kasb") == ICONS / "default.png"
    assert craft_icon(None) == ICONS / "default.png"


def test_certificate_pdf_long_names_render(app, seeded):
    from app.services.certificate_pdf import render_certificate

    u = make_user(phone="+998935550001", name="Ozodaxon Gʻaniyeva Abdurahmonova Qodirovna Toshkentlik")
    cert = Certificate(code="LONG01", user_id=u.id, craft_id=seeded.id, lessons_count=10)
    db.session.add(cert)
    db.session.commit()
    seeded.name = "Go'zallik saloni: manikyur, makiyaj, soch turmagi va boshqa ko'plab yo'nalishlar"
    assert render_certificate(cert, "https://example.org/akademiya/sertifikat/LONG01").startswith(b"%PDF")


def test_unknown_certificate_404(client):
    assert client.get("/akademiya/sertifikat/NOPE").status_code == 404


# ---------------------------------------------------------------- supplies link

def test_supply_links_admin_and_display(client, seeded, admin):
    from app.models import SupplyLink

    login(client, phone="909998877")
    url = "/admin/kasblar/tikuvchilik"
    assert client.get("/admin/kasblar").status_code == 200
    assert client.post(url, data={"url": "http://t.me/mato", "title": "Mato"}).status_code == 400
    assert client.post(url, data={"url": "javascript:alert(1)", "title": "Mato"}).status_code == 400
    assert "Kerakli narsalarni qayerdan" not in html.unescape(client.get("/akademiya/tikuvchilik").get_data(as_text=True))

    client.post(url, data={"url": "@mato_bozori", "title": "Mato bozori", "region": "Samarqand"})
    client.post(url, data={"url": "instagram.com/furnitura_uz", "title": "Furnitura do'koni"})
    client.post(url, data={"url": "https://shop.example.uz/ip", "title": "Iplar do'koni", "note": "Yetkazib berish bor"})
    assert client.post(url, data={"url": "https://t.me/mato_bozori", "title": "Dublikat"}).status_code == 400
    links = academy_svc_links(seeded)
    assert [(l.platform, l.url) for l in links] == [
        ("telegram", "https://t.me/mato_bozori"), ("instagram", "https://instagram.com/furnitura_uz"),
        ("website", "https://shop.example.uz/ip")]

    # reorder and delete
    client.post(url, data={"action": "down", "id": links[0].id})
    assert academy_svc_links(seeded)[1].platform == "telegram"
    client.post(url, data={"action": "delete", "id": links[2].id})
    assert len(academy_svc_links(seeded)) == 2

    page = html.unescape(client.get("/akademiya/tikuvchilik").get_data(as_text=True))
    assert "Kerakli narsalarni qayerdan olish mumkin" in page and "Mato bozori" in page and "javobgar emas" in page
    lesson_page = html.unescape(client.get(f"/akademiya/tikuvchilik/dars/{seeded.lessons[0].id}").get_data(as_text=True))
    assert "Mato bozori" in lesson_page
    link = db.session.scalar(select(SupplyLink).where(SupplyLink.platform == "telegram"))
    warn = client.get(f"/akademiya/tikuvchilik/tashqi-havola/{link.id}").get_data(as_text=True)
    assert "https://t.me/mato_bozori" in warn and 'rel="noopener noreferrer nofollow"' in warn
    # a link of another craft is not reachable through this craft
    assert client.get(f"/akademiya/smm/tashqi-havola/{link.id}").status_code == 404


def academy_svc_links(craft):
    return svc.supply_links(craft)


def test_only_admin_edits_supplies(client, seeded, user):
    login(client)
    assert client.post("/admin/kasblar/tikuvchilik", data={"url": "https://x.uz", "title": "X"}).status_code == 403


@pytest.mark.parametrize("raw,expected", [
    ("@mato_uz", "https://t.me/mato_uz"),
    ("t.me/mato_uz", "https://t.me/mato_uz"),
    ("https://www.instagram.com/x", "https://www.instagram.com/x"),
    ("http://site.uz", None),
    ("@a", None),
    ("https://bad url", None),
])
def test_normalize_supply_url(raw, expected):
    assert svc.normalize_supply_url(raw) == expected


# ---------------------------------------------------------------- content review

def test_review_requires_admin(client, seeded, user):
    login(client)
    assert client.get("/admin/kontent").status_code == 403


def test_review_page_and_actions(client, seeded, admin):
    login(client, phone="909998877")
    lesson = seeded.lessons[0]
    assert lesson.youtube_id not in client.get("/admin/kontent").get_data(as_text=True)  # nothing unchecked
    page = client.get("/admin/kontent?holat=approved").get_data(as_text=True)
    assert lesson.youtube_id in page and "Nega tanlangan" in page

    client.post(f"/admin/kontent/{lesson.id}", data={"action": "approve", "minutes": "12"})
    assert lesson.status == "approved" and lesson.video_minutes == 12

    # reject requires a note
    client.post(f"/admin/kontent/{lesson.id}", data={"action": "reject"})
    assert lesson.status == "approved"
    client.post(f"/admin/kontent/{lesson.id}", data={"action": "reject", "note": "Ovoz sifati past"})
    assert lesson.status == "rejected" and lesson.review_note == "Ovoz sifati past"

    # replace -> back to unchecked with new id
    client.post(f"/admin/kontent/{lesson.id}", data={"action": "replace", "new_video": "https://youtu.be/AAAAAAAAAAA"})
    assert lesson.youtube_id == "AAAAAAAAAAA" and lesson.status == "unchecked" and lesson.video_title == "Test video"


def test_replace_with_dead_video_is_refused(client, seeded, admin, monkeypatch):
    monkeypatch.setattr(youtube, "check_video", lambda vid, **kw: VideoCheck("missing"))
    login(client, phone="909998877")
    lesson = seeded.lessons[0]
    old = lesson.youtube_id
    client.post(f"/admin/kontent/{lesson.id}", data={"action": "replace", "new_video": "https://youtu.be/BBBBBBBBBBB"})
    assert lesson.youtube_id == old


def test_csv_export(client, seeded, admin):
    login(client, phone="909998877")
    resp = client.get("/admin/kontent.csv")
    text = resp.data.decode("utf-8-sig")
    assert resp.mimetype == "text/csv"
    assert text.splitlines()[0].startswith("id,kasb,tartib")
    assert len(text.strip().splitlines()) == 1 + 8 + 18 + 12 + 12 + 10 + 38 + 28 + 12  # +8 ayol mentorlar, +12 handmade taqinchoqlar
    assert "fVnH5MvEQsg" in text


def test_check_all_videos_demotes_dead(seeded):
    approve_all(seeded)
    dead = seeded.lessons[3].youtube_id
    stats = svc.check_all_videos(verify_video=lambda vid: VideoCheck("missing" if vid == dead else "ok"))
    assert stats == {"ok": 8 + 18 + 12 + 12 + 10 + 38 + 28 + 12 - 1, "missing": 1, "error": 0}
    assert seeded.lessons[3].status == "unchecked" and "ochilmadi" in seeded.lessons[3].review_note
    assert seeded.lessons[2].status == "approved"


def test_check_all_videos_network_error_keeps_status(seeded):
    approve_all(seeded)
    svc.check_all_videos(verify_video=lambda vid: VideoCheck("error"))
    assert all(lesson.status == "approved" for lesson in seeded.lessons)


# ---------------------------------------------------------------- masters

def master_form(**over):
    data = {"craft": "tikuvchilik", "level": "boshlangich", "title": "Tugma qadash usullari",
            "theory": "Tugma qadashning uch usuli bor. " * 4, "task": "Bitta ko'ylakka 3 ta tugma qadang.",
            "video": "https://www.youtube.com/watch?v=CCCCCCCCCCC", "video_lang": "uz-latn"}
    for i in range(3):
        data[f"q{i}_text"] = f"{i + 1}-savol matni?"
        data[f"q{i}_opt0"], data[f"q{i}_opt1"] = "Ha", "Yo'q"
        data[f"q{i}_correct"] = "0"
    data.update(over)
    return data


@pytest.fixture
def usta(app):
    return make_user(phone="+998935551111", role="usta", name="Usta Nodira")


def test_master_lesson_flow(client, seeded, usta, admin):
    login(client, phone="935551111")
    resp = client.post("/akademiya/usta/yangi", data=master_form())
    assert resp.status_code == 302
    lesson = db.session.scalar(select(Lesson).where(Lesson.author_id == usta.id))
    assert lesson.status == "unchecked" and lesson.youtube_id == "CCCCCCCCCCC" and len(lesson.questions) == 3
    assert lesson.position == 19
    # author can preview, others cannot
    assert client.get(f"/akademiya/tikuvchilik/dars/{lesson.id}").status_code == 200
    client.post("/kirish/chiqish")
    assert client.get(f"/akademiya/tikuvchilik/dars/{lesson.id}").status_code == 404

    # admin rejects with reason -> master sees it
    login(client, phone="909998877")
    client.post(f"/admin/kontent/{lesson.id}", data={"action": "reject", "note": "Video boshqa mavzuda"})
    client.post("/kirish/chiqish")
    login(client, phone="935551111")
    assert "Video boshqa mavzuda" in client.get("/akademiya/usta/").get_data(as_text=True)

    # master edits -> back to review
    client.post(f"/akademiya/usta/{lesson.id}", data=master_form(title="Tugma qadash: 3 usul"))
    assert lesson.status == "unchecked" and lesson.title == "Tugma qadash: 3 usul"

    # approved -> visible with author name, phone never shown
    lesson.status = "approved"
    db.session.commit()
    client.post("/kirish/chiqish")
    page = client.get(f"/akademiya/tikuvchilik/dars/{lesson.id}").get_data(as_text=True)
    assert "Usta Nodira" in page and "+998935551111" not in page


def test_master_cannot_edit_others(client, seeded, usta):
    other = make_user(phone="+998935552222", role="usta", name="Boshqa usta")
    login(client, phone="935551111")
    client.post("/akademiya/usta/yangi", data=master_form())
    lesson = db.session.scalar(select(Lesson).where(Lesson.author_id == usta.id))
    client.post("/kirish/chiqish")
    login(client, phone="935552222")
    assert client.get(f"/akademiya/usta/{lesson.id}").status_code == 403
    assert other.role == "usta"


def test_master_validation(client, seeded, usta, monkeypatch):
    login(client, phone="935551111")
    resp = client.post("/akademiya/usta/yangi", data=master_form(video="https://vimeo.com/123", q1_correct="", theory="qisqa"))
    assert resp.status_code == 400
    monkeypatch.setattr(youtube, "check_video", lambda vid, **kw: VideoCheck("missing"))
    resp = client.post("/akademiya/usta/yangi", data=master_form())
    assert resp.status_code == 400 and "ochilmadi" in html.unescape(resp.get_data(as_text=True))
    assert db.session.scalar(select(Lesson).where(Lesson.author_id == usta.id)) is None


def test_regular_user_cannot_add_lessons(client, seeded, user):
    login(client)
    assert client.get("/akademiya/usta/yangi").status_code == 403


def test_master_telegram_optin(client, seeded, usta):
    login(client, phone="935551111")
    assert client.post("/akademiya/usta/profil", data={"telegram_url": "https://evil.com/x"}).status_code == 400
    client.post("/akademiya/usta/profil", data={"telegram_url": "https://t.me/nodira_usta"})
    assert usta.telegram_url == "https://t.me/nodira_usta" and usta.show_telegram is False
    client.post("/akademiya/usta/profil", data={"telegram_url": "https://t.me/nodira_usta", "show_telegram": "yes"})
    assert usta.show_telegram is True


def test_save_lesson_service_direct(app, seeded, usta):
    with pytest.raises(ValidationError) as exc:
        svc.save_lesson(usta, master_form(craft="nope"))
    assert "craft" in exc.value.errors


def test_review_can_fix_video_language(client, seeded, admin):
    login(client, phone="909998877")
    lesson = svc.get_craft("chocoberry").lessons[0]
    client.post(f"/admin/kontent/{lesson.id}", data={"action": "note", "video_lang": "ru"})
    assert lesson.video_lang == "ru"
    client.post(f"/admin/kontent/{lesson.id}", data={"action": "note", "video_lang": "xx"})
    assert lesson.video_lang == "ru"


def test_review_filter_by_craft(client, seeded, admin):
    login(client, phone="909998877")
    page = client.get("/admin/kontent?holat=all&kasb=chocoberry").get_data(as_text=True)
    assert "v94pw-AFhlo" in page and "fVnH5MvEQsg" not in page


def test_seed_adds_new_course_to_existing_db(app):
    """Production DB seeded before chocoberry existed gets the new course on next seed."""
    from app.content import chocoberry
    svc.seed_academy()
    craft = svc.get_craft("chocoberry")
    for lesson in list(craft.lessons):
        db.session.delete(lesson)
    db.session.delete(craft)
    db.session.commit()
    created = svc.seed_academy()
    assert created == {"crafts": 1, "lessons": len(chocoberry.LESSONS), "approved": 0}


def test_seed_approves_old_unchecked_lessons_but_respects_later_reviews(app):
    """A database seeded before owner approval gets its never-reviewed built-in lessons approved;
    rejected lessons, demoted lessons (with a note) and masters' lessons are not touched."""
    svc.seed_academy()
    craft = svc.get_craft("gips")
    never, rejected, demoted = craft.lessons[0], craft.lessons[1], craft.lessons[2]
    never.status, never.review_note = "unchecked", None
    rejected.status, rejected.review_note = "rejected", "Ovoz past"
    demoted.status, demoted.review_note = "unchecked", "Video ochilmadi"
    usta = make_user(phone="+998935559999", role="usta")
    own = Lesson(craft=craft, author=usta, title="Usta darsi", theory="x" * 60, task="topshiriq matni",
                 level="orta", youtube_id="DDDDDDDDDDD", status="unchecked")
    db.session.add(own)
    db.session.commit()
    created = svc.seed_academy()
    assert created["approved"] == 1
    assert never.status == "approved"
    assert rejected.status == "rejected" and demoted.status == "unchecked" and own.status == "unchecked"


def test_all_course_videos_unique_and_valid(app):
    """Every built-in lesson has a valid YouTube ID, 3 quiz questions with a valid answer, and no video is reused."""
    from app.content import ALL_COURSES
    from app.models import LESSON_LEVELS, VIDEO_LANGS
    ids = []
    for course in ALL_COURSES:
        for item in course.LESSONS:
            assert parse_youtube_id(item["video"]["id"]) == item["video"]["id"]
            assert item["video"]["lang"] in VIDEO_LANGS and item["level"] in LESSON_LEVELS
            assert len(item["quiz"]) == 3
            for text, options, correct in item["quiz"]:
                assert 0 <= correct < len(options)
            ids.append(item["video"]["id"])
    assert len(ids) == len(set(ids))


def test_supply_link_district(client, seeded, admin):
    login(client, phone="909998877")
    url = "/admin/kasblar/tikuvchilik"
    page = html.unescape(client.get(url).get_data(as_text=True))
    assert page.index('id="f-region"') < page.index('id="f-district"') < page.index('id="f-url"')
    # district must belong to the chosen region; it needs a real region, not "whole country"
    assert client.post(url, data={"url": "@a_mato", "title": "A", "region": "Buxoro", "district": "Urgut"}).status_code == 400
    assert client.post(url, data={"url": "@a_mato", "title": "A", "region": "Butun O'zbekiston",
                                  "district": "Urgut tumani"}).status_code == 400
    assert client.post(url, data={"url": "@a_mato", "title": "Urgut mato", "region": "Samarqand",
                                  "district": "Urgut"}).status_code == 302
    client.post(url, data={"url": "@b_mato", "title": "Viloyat mato", "region": "Samarqand"})
    links = academy_svc_links(seeded)
    assert [(l.region, l.district) for l in links] == [("Samarqand", "Urgut tumani"), ("Samarqand", None)]
    public = html.unescape(client.get("/akademiya/tikuvchilik").get_data(as_text=True))
    assert "Urgut tumani, Samarqand" in public


def test_mentors_course_is_first_and_complete(client, seeded):
    crafts = svc.list_crafts()
    assert crafts[0].slug == "ayol-mentorlar"
    mentors = crafts[0]
    assert len(mentors.lessons) == 8
    assert all(l.status == "approved" and "so'rovi" in l.review_note for l in mentors.lessons)
    assert all(len(l.questions) == 3 and len(l.youtube_id) == 11 for l in mentors.lessons)
    assert len({l.youtube_id for l in mentors.lessons}) == 8
    page = html.unescape(client.get("/akademiya/").get_data(as_text=True))
    assert page.index("Ayol mentorlar") < page.index("Tikuvchilik")
    first = html.unescape(client.get(f"/akademiya/ayol-mentorlar/dars/{mentors.lessons[0].id}").get_data(as_text=True))
    assert "WBrmNHYTjss" in first and "Shohida Ibragimova" in first


def test_mentor_guide_shown_apart_from_crafts(client, seeded):
    page = html.unescape(client.get("/akademiya/").get_data(as_text=True))
    assert 'class="guide-feature"' in page and "Bu kasb emas" in page
    assert page.index("guide-feature") < page.index(">Kasblar<") < page.index("Tikuvchilik")
    craft_list = page[page.index(">Kasblar<"):]
    assert "Ayol mentorlar" not in craft_list
    guide_page = html.unescape(client.get("/akademiya/ayol-mentorlar").get_data(as_text=True))
    assert "craft-hero--guide" in guide_page and "Shohida Ibragimova, Nargiz Sattarova" in guide_page
    assert "craft-hero--guide" not in client.get("/akademiya/tikuvchilik").get_data(as_text=True)


def test_handmade_jewelry_lessons(seeded):
    handmade = svc.get_craft("handmade")
    titles = [l.title for l in handmade.lessons]
    for t in ("Tillaqosh: marvaridli toj", "Zebigardon: kelin bo'yinbog'i", "Kelin diademasi", "Qizlar uchun obodok"):
        assert t in titles
    new = [l for l in handmade.lessons if "so'rovi" in (l.review_note or "")]
    assert len(new) == 12 and all(l.status == "approved" and len(l.questions) == 3 for l in new)
    old = [l for l in handmade.lessons if l not in new]
    assert len(old) == 8 and all("egasi tomonidan" in l.review_note for l in old)
