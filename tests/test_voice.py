import io

from flask import url_for

from app.services import voice as v


def test_keyword_commands_without_ai(app):
    with app.test_request_context():
        r = v.intent("Akademiyani och", url_for, use_ai=False)
        assert r == {"action": "go", "command": "academy", "url": "/akademiya/", "text": "Akademiyani och", "confident": True}
        assert v.intent("Bozorga o'tish", url_for, use_ai=False)["url"] == "/bozor/"
        assert v.intent("Tikuvchilik darsini och", url_for, use_ai=False)["url"] == "/akademiya/tikuvchilik"
        assert v.intent("ko'ylak hisobla", url_for, use_ai=False)["url"] == "/studiya/kuylak"
        assert v.intent("keyingi dars", url_for, use_ai=False)["action"] == "next"
        assert v.intent("qidir sovun gul", url_for, use_ai=False) == {"action": "search", "text": "qidir sovun gul",
                                                                      "confident": True, "q": "sovun gul"}
        assert v.intent("bugun havo qanday", url_for, use_ai=False)["action"] == "none"


def test_ai_can_only_pick_from_the_list(app, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    with app.test_request_context():
        monkeypatch.setattr(v, "_gemini", lambda parts, **kw: '{"command": "orders"}')
        r = v.intent("ish topmoqchiman uydan", url_for)
        assert r["url"] == "/buyurtmalar/" and r["confident"] is False   # asks "did you mean" first
        monkeypatch.setattr(v, "_gemini", lambda parts, **kw: '{"command": "https://evil.example"}')
        assert v.intent("ish topmoqchiman uydan", url_for)["action"] == "none"


def test_calculator_fill_and_submit(app, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(v, "_gemini", lambda parts, **kw:
                        '{"material_cost": 50000, "hours_per_item": 3, "hourly_rate": 20000, "items_per_month": 1e9}')
    with app.test_request_context():
        r = v.handle("material ellik ming, uch soat, soatiga yigirma ming, hisobla", "/kalkulyator/", url_for)
        assert r["action"] == "calc_fill" and r["submit"] is True
        assert r["fields"] == {"material_cost": "50000", "hours_per_item": "3", "hourly_rate": "20000"}  # out of range dropped
        assert v.handle("hisobla", "/kalkulyator/", url_for)["action"] == "calc_submit"
        assert v.handle("hisobla", "/", url_for)["url"] == "/kalkulyator/"   # elsewhere it opens the calculator


def test_speech_endpoint_checks_audio_and_keeps_nothing(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    seen = {}

    def fake_transcribe(audio, mime, lang):
        seen["size"], seen["mime"] = len(audio), mime
        return "bozor"
    monkeypatch.setattr(v, "transcribe", fake_transcribe)
    resp = client.post("/ovoz/", data={"audio": (io.BytesIO(b"x" * 2000), "ovoz", "audio/webm"), "page": "/"},
                       content_type="multipart/form-data")
    assert resp.get_json()["url"] == "/bozor/" and seen == {"size": 2000, "mime": "audio/webm"}
    assert client.post("/ovoz/", data={}).status_code == 400


def test_transcribe_validates_before_calling_ai(monkeypatch):
    called = []
    monkeypatch.setattr(v, "_gemini", lambda *a, **k: called.append(1) or "")
    import pytest
    from app.services import ValidationError
    with pytest.raises(ValidationError):
        v.transcribe(b"x" * 10, "video/mp4", "uz")
    with pytest.raises(ValidationError):
        v.transcribe(b"x" * (v.AUDIO_MAX_BYTES + 1), "audio/webm", "uz")
    assert called == []


def test_text_endpoint_and_tts_fallback(client, monkeypatch):
    monkeypatch.delenv("AZURE_SPEECH_KEY", raising=False)
    assert client.post("/ovoz/matn", data={"text": "Imkoniyatlar", "page": "/"}).get_json()["url"] == "/imkoniyatlar/"
    assert client.post("/ovoz/oqish", data={"text": "Salom"}).status_code == 404   # browser voice is used instead


def test_tts_uses_azure_and_caches(monkeypatch):
    monkeypatch.setenv("AZURE_SPEECH_KEY", "az")
    monkeypatch.setenv("AZURE_SPEECH_REGION", "westeurope")
    calls = []

    class Resp:
        ok, status_code, content = True, 200, b"ID3mp3"

    def fake_post(url, data, timeout, headers):
        calls.append((url, data, headers))
        return Resp()
    monkeypatch.setattr(v.requests, "post", fake_post)
    v._TTS_CACHE.clear()
    assert v.speak("Salom <dunyo>", "uz") == b"ID3mp3"
    assert v.speak("Salom <dunyo>", "uz") == b"ID3mp3" and len(calls) == 1
    url, body, headers = calls[0]
    assert url == "https://westeurope.tts.speech.microsoft.com/cognitiveservices/v1"
    assert b"uz-UZ-MadinaNeural" in body and b"&lt;dunyo&gt;" in body and headers["Ocp-Apim-Subscription-Key"] == "az"


def test_mic_button_and_consent_on_pages(client):
    page = client.get("/").get_data(as_text=True)
    assert 'class="icon-btn voice-btn" type="button" hidden data-voice' in page
    assert "data-voice-consent" in page and 'name="csrf-token"' in page and "/static/js/voice.js" in page
    privacy = client.get("/maxfiylik").get_data(as_text=True)
    assert 'id="ovoz"' in privacy and "Google Gemini" in privacy
