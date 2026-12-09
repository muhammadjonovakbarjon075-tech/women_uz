"""Fason rasmidan andoza: rasmni tekshirish, AI javobini tozalash, andoza sahifasiga ulash."""
import html
import io
import json

import pytest
from PIL import Image

from app.services import ValidationError
from app.services import style as S
from app.studio.formulas import dress
from app.studio.formulas import measurements as M

from .test_studio import FORM

GOOD = {"garment": "kuylak", "summary": "Yengsiz, belli, tizzagacha yozgi ko'ylak.", "length": "tizza",
        "sleeve": "yengsiz", "fit": "keng", "fabrics": ["Shtapel", "Paxta"], "details": ["Bel bog'ich"],
        "extra_steps": ["Bel bog'ich uchun 6 sm enli, 150 sm uzun tasma kesing va ikki buklab tiking."]}


def png(size=(600, 800), color=(200, 120, 160), fmt="PNG"):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, fmt)
    return buf.getvalue()


# ---------------------------------------------------------------- image checks

def test_prepare_image_makes_small_jpeg_without_metadata():
    img = Image.new("RGB", (3000, 2000), (10, 20, 30))
    exif = Image.Exif()
    exif[0x010F] = "PhoneMaker"  # camera make
    buf = io.BytesIO()
    img.save(buf, "JPEG", exif=exif)
    out = S.prepare_image(buf.getvalue())
    result = Image.open(io.BytesIO(out))
    assert result.format == "JPEG" and max(result.size) == S.MAX_SIDE
    assert not result.getexif()


@pytest.mark.parametrize("data, code", [
    (b"", "err.photo_missing"),
    (b"not an image at all", "err.photo_format"),
    (png((80, 80)), "err.style_photo_small"),
])
def test_prepare_image_rejects_bad_files(data, code):
    with pytest.raises(ValidationError) as exc:
        S.prepare_image(data)
    assert exc.value.errors["photo"] == code


def test_prepare_image_rejects_gif():
    with pytest.raises(ValidationError):
        S.prepare_image(png(fmt="GIF"))


# ---------------------------------------------------------------- AI answer is never trusted as is

def test_sanitize_keeps_only_allowed_values():
    raw = dict(GOOD, length="juda uzun", fit="???", sleeve="balloon", summary="x" * 900,
               extra_steps=["a" * 500] * 20, fabrics="Shtapel")
    s = S.sanitize(raw)
    assert s["length"] == "tizza" and s["fit"] == "oddiy" and s["sleeve"] == "uzun"
    assert len(s["summary"]) == 300 and len(s["extra_steps"]) == 6 and len(s["extra_steps"][0]) == 220
    assert s["fabrics"] == []


def test_sanitize_skirt_and_pants_have_no_sleeves():
    assert S.sanitize(dict(GOOD, garment="yubka"))["sleeve"] == "yengsiz"
    assert S.sanitize(dict(GOOD, garment="shim", sleeve="uzun"))["sleeve"] == "yengsiz"


@pytest.mark.parametrize("raw", [dict(GOOD, garment="boshqa"), dict(GOOD, garment="kurtka"), {}])
def test_sanitize_rejects_non_garments(raw):
    with pytest.raises(S.StyleError) as exc:
        S.sanitize(raw)
    assert exc.value.code == "not_garment"


def test_form_values_follow_style():
    assert S.form_values(S.sanitize(GOOD)) == {"dress_length": "100", "flare": "9", "sleeve_style": "none",
                                                "silhouette": "free"}
    short = S.form_values(S.sanitize(dict(GOOD, sleeve="kalta", length="maxi", fit="tor", waist="belli")))
    assert short == {"dress_length": "135", "flare": "1", "sleeve_style": "sleeve", "sleeve_length": "22",
                     "silhouette": "fitted"}
    assert S.form_values(S.sanitize(dict(GOOD, garment="yubka", length="midi"))) == {"skirt_length": "75"}
    pants = S.form_values(S.sanitize(dict(GOOD, garment="shim", length="midi", fit="keng")))
    assert pants == {"pants_length": "88", "bottom": "54"}
    # every preset is a valid measurement
    for key, value in {**short, **pants, "skirt_length": "95", "dress_length": "85"}.items():
        if key in M.FIELDS:
            assert M.FIELDS[key][2] <= float(value) <= M.FIELDS[key][3]


class FakeResp:
    def __init__(self, status, payload):
        self.status_code, self._payload = status, payload
        self.ok = status < 400

    def json(self):
        return self._payload


def test_analyze_uses_next_model_when_busy(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    calls = []

    def fake_post(url, **kw):
        calls.append(url)
        if len(calls) == 1:
            return FakeResp(503, {})
        part = {"text": json.dumps(GOOD)}
        assert kw["json"]["contents"][0]["parts"][0]["inline_data"]["mime_type"] == "image/jpeg"
        return FakeResp(200, {"candidates": [{"content": {"parts": [part]}}]})

    monkeypatch.setattr(S.requests, "post", fake_post)
    assert S.analyze(b"jpeg")["sleeve"] == "yengsiz"
    assert len(calls) == 2


def test_analyze_without_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(S.StyleError) as exc:
        S.analyze(b"jpeg")
    assert exc.value.code == "not_configured"


# ---------------------------------------------------------------- sleeveless dress

def test_sleeveless_dress_has_no_sleeve_piece():
    m = M.parse("dress", FORM)
    built = dress.build(m, sleeveless=True)
    assert [p.key for p in built["pieces"]] == ["front", "back"]
    assert "sleeve_cap_len" not in built["checks"]


# ---------------------------------------------------------------- pages

def upload(client, data=None, consent=True):
    form = {"photo": (io.BytesIO(data if data is not None else png()), "dress.png")}
    if consent:
        form["consent"] = "yes"
    return client.post("/studiya/fason", data=form, content_type="multipart/form-data")


def test_style_page_and_studio_link(client):
    assert client.get("/studiya/fason").status_code == 200
    assert "/studiya/fason" in client.get("/studiya/").data.decode()


def test_upload_requires_consent(client, monkeypatch):
    monkeypatch.setattr(S, "analyze", lambda jpeg: pytest.fail("must not call AI without consent"))
    resp = upload(client, consent=False)
    assert resp.status_code == 400 and "rozilik" in html.unescape(resp.data.decode())


def test_bad_file_is_rejected(client, monkeypatch):
    monkeypatch.setattr(S, "analyze", lambda jpeg: pytest.fail("must not call AI for a bad file"))
    resp = upload(client, data=b"%PDF-1.4 fake")
    assert resp.status_code == 400 and "JPG, PNG" in resp.data.decode()


def test_not_garment_message(client, monkeypatch):
    def fake(jpeg):
        raise S.StyleError("not_garment")
    monkeypatch.setattr(S, "analyze", fake)
    resp = upload(client)
    assert resp.status_code == 400 and "topilmadi" in html.unescape(resp.data.decode())


def test_full_flow_photo_to_sleeveless_pattern(client, monkeypatch):
    monkeypatch.setattr(S, "analyze", lambda jpeg: S.sanitize(GOOD))
    resp = upload(client)
    page = html.unescape(resp.data.decode())
    assert resp.status_code == 200
    assert "Yengsiz, belli" in page and "/studiya/kuylak?fason=1" in page

    # the pattern page is prefilled from the style
    page = html.unescape(client.get("/studiya/kuylak?fason=1").data.decode())
    assert "Andoza siz yuklagan fasonga moslandi" in page
    assert 'name="dress_length" inputmode="decimal" value="100"' in page
    assert '<option value="none" selected>' in page
    assert '<option value="free" selected>' in page  # GOOD has no "waist" -> free silhouette

    # calculate with the user's own measurements: no sleeve piece, sleeveless steps and AI extra steps
    data = dict(FORM, sleeve_style="none", flare="9", fason="1")
    page = html.unescape(client.post("/studiya/kuylak", data=data).data.decode())
    assert "Qo'ltiq o'mizlari" in page and "Bel bog'ich uchun 6 sm" in page and "qiyiq tasma (beyka)" in page
    assert ">YENG<" not in page and "Yeng boshini o'mizga" not in page

    # without ?fason the ordinary page stays as before
    plain = html.unescape(client.get("/studiya/kuylak").data.decode())
    assert "Andoza siz yuklagan fasonga moslandi" not in plain and '<option value="none" selected>' not in plain


def test_style_does_not_leak_to_other_garments(client, monkeypatch):
    monkeypatch.setattr(S, "analyze", lambda jpeg: S.sanitize(GOOD))
    upload(client)
    page = html.unescape(client.get("/studiya/yubka?fason=1").data.decode())
    assert "Andoza siz yuklagan fasonga moslandi" not in page


def test_sleeveless_pdf(client):
    resp = client.post("/studiya/kuylak/andoza.pdf", data=dict(FORM, sleeve_style="none"))
    assert resp.status_code == 200 and resp.data[:4] == b"%PDF"


def test_russian_style_page(client):
    client.post("/til/ru")
    page = html.unescape(client.get("/studiya/fason").data.decode())
    assert "Фасон по фото" in page and "Rasmdan fason" not in page


def test_fitted_style_preselects_fitted_silhouette(client, monkeypatch):
    monkeypatch.setattr(S, "analyze", lambda jpeg: S.sanitize(dict(GOOD, waist="belli", sleeve="kalta")))
    page = html.unescape(upload(client).data.decode())
    assert "belga moslangan" in page
    page = html.unescape(client.get("/studiya/kuylak?fason=1").data.decode())
    assert '<option value="fitted" selected>' in page and 'name="sleeve_length" inputmode="decimal" value="22"' in page
