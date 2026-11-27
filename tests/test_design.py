"""Craft visuals, photo credits and the national-motif design layer."""
from app.content import craft_photos
from app.extensions import db
from app.models import Craft


def _craft(slug="tikuvchilik", name="Tikuvchilik"):
    c = Craft(slug=slug, name=name, description="Tavsif", position=1)
    db.session.add(c)
    db.session.commit()
    return c


def test_every_photo_record_is_complete_and_free_licensed():
    for slug, rec in craft_photos.PHOTOS.items():
        assert (craft_photos.STATIC / rec["file"]).is_file(), f"missing file for {slug}"
        if rec.get("owner_supplied"):
            continue  # provided by the site owner, shown as such on /rasmlar
        for key in ("file", "author", "license", "source", "w", "h"):
            assert rec.get(key), (slug, key)
        assert rec["license"].startswith(("CC0", "CC BY", "Public domain")), (slug, rec["license"])
        assert rec["source"].startswith("https://commons.wikimedia.org/wiki/File:")


def test_craft_without_photo_gets_drawn_illustration(client, app):
    _craft(slug="yangi-kasb", name="Yangi kasb")
    body = client.get("/akademiya/").data.decode()
    assert 'class="craft-art' in body


def test_credits_page_lists_authors(client, app):
    for slug in craft_photos.PHOTOS:
        _craft(slug=slug, name=slug.title())
    resp = client.get("/rasmlar")
    assert resp.status_code == 200
    body = resp.data.decode()
    for rec in craft_photos.PHOTOS.values():
        assert (rec["license"] or "Sayt egasi taqdim etgan") in body


def test_photo_is_self_hosted_and_lazy(client, app):
    if not craft_photos.PHOTOS:
        return
    slug = next(iter(craft_photos.PHOTOS))
    _craft(slug=slug, name="Kasb")
    body = client.get("/").data.decode()
    assert f'/static/img/crafts/{slug}.webp' in body and 'loading="lazy"' in body
    assert "upload.wikimedia.org" not in body


def test_motion_respects_reduced_motion_and_no_inline_styles(client):
    css = client.get("/static/css/app.css").data.decode()
    assert "prefers-reduced-motion: no-preference" in css
    assert "%23" in css and "data:image/svg+xml" in css  # ornaments are encoded data URIs
    body = client.get("/").data.decode()
    assert ' style="' not in body  # CSP forbids inline styles


def _png(w=900, h=600, fmt="PNG"):
    from io import BytesIO

    from PIL import Image

    buf = BytesIO()
    Image.new("RGB", (w, h), (120, 80, 200)).save(buf, fmt)
    buf.seek(0)
    return buf


def test_admin_can_replace_and_reset_craft_photo(client, app, admin):
    from .conftest import login

    _craft(slug="gips", name="Gips")
    login(client, phone="909998877")
    resp = client.post("/admin/kasblar/gips/rasm", data={"photo": (_png(), "a.png"), "credit": "Malika"},
                       content_type="multipart/form-data")
    assert resp.status_code == 302
    c = db.session.scalar(db.select(Craft).where(Craft.slug == "gips"))
    assert c.photo_version == 1 and c.photo_webp[:4] == b"RIFF"
    img = client.get("/akademiya/gips/rasm.webp?v=1")
    assert img.status_code == 200 and img.mimetype == "image/webp" and "immutable" in img.headers["Cache-Control"]
    assert "/akademiya/gips/rasm.webp?v=1" in client.get("/akademiya/").data.decode()
    assert "Malika" in client.get("/rasmlar").data.decode()
    client.post("/admin/kasblar/gips/rasm", data={"action": "remove"})
    assert client.get("/akademiya/gips/rasm.webp?v=1").status_code == 404


def test_photo_upload_rejects_bad_files(client, app, admin):
    from io import BytesIO

    from .conftest import login

    _craft(slug="gips", name="Gips")
    login(client, phone="909998877")
    for payload in ((BytesIO(b"not an image"), "x.png"), (_png(100, 80), "small.png"), (_png(fmt="GIF"), "a.gif")):
        client.post("/admin/kasblar/gips/rasm", data={"photo": payload}, content_type="multipart/form-data")
    assert db.session.scalar(db.select(Craft.photo_version).where(Craft.slug == "gips")) == 0


def test_only_admin_uploads_photos(client, app, user):
    from .conftest import login

    _craft(slug="gips", name="Gips")
    login(client)
    resp = client.post("/admin/kasblar/gips/rasm", data={"photo": (_png(), "a.png")}, content_type="multipart/form-data")
    assert resp.status_code == 403
