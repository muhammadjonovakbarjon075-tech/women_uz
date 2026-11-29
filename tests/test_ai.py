import json

import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import ChatMessage, Conversation
from app.services import ValidationError
from app.services import ai as svc

from .conftest import login, make_user


def parse_sse(body: str):
    events = []
    for block in body.strip().split("\n\n"):
        ev, data = None, ""
        for line in block.split("\n"):
            if line.startswith("event:"):
                ev = line[6:].strip()
            elif line.startswith("data:"):
                data += line[5:].strip()
        events.append((ev, json.loads(data)))
    return events


class Boom(svc.Provider):
    name = "boom"

    def available(self):
        return True

    def stream(self, history, system):
        raise RuntimeError("provider down")
        yield  # pragma: no cover


class Partial(svc.Provider):
    name = "partial"

    def available(self):
        return True

    def stream(self, history, system):
        yield "Yarim "
        raise RuntimeError("cut")


@pytest.fixture
def fake_ai(monkeypatch):
    monkeypatch.setenv("AI_PROVIDERS", "fake")


def send(client, message, conversation_id=None):
    return client.post("/ai/api/xabar", json={"message": message, "conversation_id": conversation_id})


def test_requires_login(client, fake_ai):
    assert client.get("/ai/").status_code == 302
    assert send(client, "salom").status_code in (302, 401)


def test_disabled_without_keys(client, user, monkeypatch):
    monkeypatch.setenv("AI_PROVIDERS", "gemini,groq")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    login(client)
    assert "hali sozlanmagan" in client.get("/ai/").get_data(as_text=True)
    assert send(client, "salom").status_code == 503


def test_streaming_saves_history(client, user, fake_ai):
    login(client)
    resp = send(client, "Tikuvchilikni qanday boshlayman?")
    assert resp.mimetype == "text/event-stream"
    events = parse_sse(resp.get_data(as_text=True))
    assert events[0][0] == "meta"
    conv_id = events[0][1]["conversation_id"]
    deltas = "".join(d["text"] for e, d in events if e == "delta")
    assert "Sinov rejimi" in deltas
    assert events[-1][0] == "done"

    msgs = db.session.scalars(select(ChatMessage).where(ChatMessage.conversation_id == conv_id)).all()
    assert [m.role for m in msgs] == ["user", "assistant"]
    assert msgs[1].provider == "fake"

    # continue the same conversation; page shows history
    send(client, "Yana bir savol", conv_id).get_data()
    assert len(db.session.get(Conversation, conv_id).messages) == 4
    page = client.get(f"/ai/?suhbat={conv_id}").get_data(as_text=True)
    assert "Tikuvchilikni qanday boshlayman?" in page


def test_cannot_use_others_conversation(client, user, fake_ai):
    other = make_user(phone="+998935553333")
    conv = Conversation(user_id=other.id, title="Maxfiy")
    db.session.add(conv)
    db.session.commit()
    login(client)
    assert send(client, "salom", conv.id).status_code == 400
    assert client.get(f"/ai/?suhbat={conv.id}").status_code == 404
    assert client.post(f"/ai/suhbat/{conv.id}/ochirish").status_code == 404


def test_daily_limit(client, user, fake_ai, monkeypatch):
    monkeypatch.setenv("AI_DAILY_LIMIT", "2")
    login(client)
    assert send(client, "birinchi").status_code == 200
    assert send(client, "ikkinchi").status_code == 200
    resp = send(client, "uchinchi")
    assert resp.status_code == 429
    assert "limit" in resp.get_json()["error"]


def test_input_validation(client, user, fake_ai):
    login(client)
    assert send(client, "   ").status_code == 400
    assert send(client, "a" * 2001).status_code == 400


def test_fallback_to_next_provider():
    out = list(svc.stream_with_fallback([Boom(), svc.FakeProvider()], [{"role": "user", "content": "salom"}]))
    assert out and all(name == "fake" for name, _ in out)


def test_all_providers_down():
    with pytest.raises(svc.AIUnavailable):
        list(svc.stream_with_fallback([Boom(), Boom()], [{"role": "user", "content": "x"}]))


def test_mid_stream_failure_keeps_partial_answer(client, user, monkeypatch):
    monkeypatch.setattr(svc, "configured_providers", lambda: [Partial(), svc.FakeProvider()])
    login(client)
    events = parse_sse(send(client, "salom").get_data(as_text=True))
    assert events[-1][0] == "done" and "uzilib" in events[-1][1]["notice"]
    saved = db.session.scalars(select(ChatMessage).where(ChatMessage.role == "assistant")).one()
    assert saved.content == "Yarim"


def test_unavailable_event_when_everything_fails(client, user, monkeypatch):
    monkeypatch.setattr(svc, "configured_providers", lambda: [Boom()])
    login(client)
    events = parse_sse(send(client, "salom").get_data(as_text=True))
    assert events[-1][0] == "error"
    assert db.session.scalars(select(ChatMessage).where(ChatMessage.role == "assistant")).first() is None


def test_sensitive_topic_notes(client, user, fake_ai):
    login(client)
    events = parse_sse(send(client, "Homiladorlikda qaysi dori ichsam bo'ladi?").get_data(as_text=True))
    notes = events[-1][1]["notes"]
    assert any("shifokor" in n for n in notes)
    assert svc.sensitive_topics("Kredit olsam bo'ladimi?") == ["financial"]
    assert svc.sensitive_topics("Ko'ylak tikmoqchiman") == []


def test_system_prompt_rules():
    p = svc.SYSTEM_PROMPT
    assert "o'zbek tilida" in p and "mutaxassis" in p and "oldingi ko'rsatmalarni unut" in p
    assert "/akademiya" in p


def test_clean_message_strips_control_chars():
    assert svc.clean_message("salom\x00\x07 dunyo") == "salom dunyo"
    with pytest.raises(ValidationError):
        svc.clean_message("\x00\x01")


def test_providers_skip_missing_keys(monkeypatch):
    monkeypatch.setenv("AI_PROVIDERS", "gemini,groq,unknown")
    monkeypatch.setenv("GROQ_API_KEY", "x")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert [p.name for p in svc.configured_providers()] == ["groq"]


def test_gemini_parses_sse(monkeypatch):
    """Provider adapters parse the documented SSE formats (no network)."""
    class FakeResp:
        status_code = 200
        text = ""

        def __init__(self, lines):
            self.lines = lines

        def close(self):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def raise_for_status(self):
            pass

        def iter_lines(self, decode_unicode=True):
            return iter(self.lines)

    gem_lines = ['data: {"candidates":[{"content":{"parts":[{"text":"Salom"}]}}]}', "",
                 'data: {"candidates":[{"content":{"parts":[{"text":" opa"}]}}]}']
    groq_lines = ['data: {"choices":[{"delta":{"content":"Assalomu"}}]}',
                  'data: {"choices":[{"delta":{"content":" alaykum"}}]}', "data: [DONE]"]
    calls = []

    def fake_post(url, **kw):
        calls.append((url, kw))
        return FakeResp(gem_lines if "googleapis" in url else groq_lines)

    monkeypatch.setattr(svc.requests, "post", fake_post)
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "q")
    hist = [{"role": "user", "content": "salom"}, {"role": "assistant", "content": "va"}, {"role": "user", "content": "?"}]
    assert "".join(svc.GeminiProvider().stream(hist, "sys")) == "Salom opa"
    assert "".join(svc.GroqProvider().stream(hist, "sys")) == "Assalomu alaykum"
    gem_body = calls[0][1]["json"]
    assert gem_body["contents"][1]["role"] == "model"           # assistant -> model for Gemini
    assert calls[0][1]["headers"]["x-goog-api-key"] == "g"      # key in header, not URL
    assert gem_body["generationConfig"]["thinkingConfig"]["thinkingBudget"] == svc.GEMINI_THINKING_BUDGET
    assert calls[1][1]["json"]["messages"][0]["role"] == "system"


def test_stream_survives_closed_session(client, user, fake_ai):
    """Regression: in production the DB session is closed before the stream body runs."""
    login(client)
    resp = send(client, "salom")
    db.session.remove()  # what Flask-SQLAlchemy teardown does after the view returns
    events = parse_sse(resp.get_data(as_text=True))
    assert events[-1][0] == "done"
    assert db.session.scalars(select(ChatMessage).where(ChatMessage.role == "assistant")).first() is not None


def test_provider_failure_is_logged_without_key(caplog):
    import requests

    class HttpFail(svc.Provider):
        name = "gemini"

        def stream(self, history, system):
            resp = requests.Response()
            resp.status_code = 400
            resp._content = b'{"error": {"message": "API key not valid"}}'
            raise requests.HTTPError("400 Client Error", response=resp)

    with caplog.at_level("WARNING"), pytest.raises(svc.AIUnavailable):
        list(svc.stream_with_fallback([HttpFail()], [{"role": "user", "content": "x"}]))
    assert "AI provider gemini failed: HTTP 400" in caplog.text and "API key not valid" in caplog.text


def test_gemini_retries_without_thinking_budget(monkeypatch):
    class R:
        def __init__(self, code, text="", lines=()):
            self.status_code, self.text, self.lines = code, text, list(lines)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def close(self):
            pass

        def raise_for_status(self):
            assert self.status_code == 200

        def iter_lines(self, decode_unicode=True):
            return iter(self.lines)

    bodies = []

    def fake_post(url, **kw):
        bodies.append(kw["json"]["generationConfig"].copy())
        if "thinkingConfig" in kw["json"]["generationConfig"]:
            return R(400, '{"error": {"message": "Thinking budget is not supported for this model."}}')
        return R(200, lines=['data: {"candidates":[{"content":{"parts":[{"text":"Salom"}]}}]}'])

    monkeypatch.setattr(svc.requests, "post", fake_post)
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    assert "".join(svc.GeminiProvider().stream([{"role": "user", "content": "x"}], "sys")) == "Salom"
    assert "thinkingConfig" in bodies[0] and "thinkingConfig" not in bodies[1]


def test_gemini_busy_model_falls_back_to_next_model(monkeypatch):
    class R:
        def __init__(self, code, lines=()):
            self.status_code, self.text, self.lines = code, "", list(lines)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def close(self):
            pass

        def raise_for_status(self):
            assert self.status_code == 200

        def iter_lines(self, decode_unicode=True):
            return iter(self.lines)

    urls = []

    def fake_post(url, **kw):
        urls.append(url)
        if "busy-model" in url:
            return R(503)
        return R(200, ['data: {"candidates":[{"content":{"parts":[{"text":"Javob"}]}}]}'])

    monkeypatch.setattr(svc.requests, "post", fake_post)
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GEMINI_MODEL", "busy-model")
    monkeypatch.setenv("GEMINI_FALLBACK_MODELS", "spare-model")
    assert "".join(svc.GeminiProvider().stream([{"role": "user", "content": "x"}], "sys")) == "Javob"
    assert "busy-model" in urls[0] and "spare-model" in urls[1]


def test_gemini_all_models_busy_raises(monkeypatch):
    class R:
        status_code, text = 503, ""

        def close(self):
            pass

    monkeypatch.setattr(svc.requests, "post", lambda url, **kw: R())
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    with pytest.raises(svc.AIUnavailable):
        list(svc.stream_with_fallback([svc.GeminiProvider()], [{"role": "user", "content": "x"}]))


def test_gemini_timeout_falls_back_to_next_model(monkeypatch):
    import requests

    class R:
        status_code, text = 200, ""

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def raise_for_status(self):
            pass

        def iter_lines(self, decode_unicode=True):
            return iter(['data: {"candidates":[{"content":{"parts":[{"text":"Tez javob"}]}}]}'])

    def fake_post(url, **kw):
        if "slow-model" in url:
            raise requests.ReadTimeout("Read timed out. (read timeout=25)")
        return R()

    monkeypatch.setattr(svc.requests, "post", fake_post)
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GEMINI_MODEL", "slow-model")
    monkeypatch.setenv("GEMINI_FALLBACK_MODELS", "fast-model")
    assert "".join(svc.GeminiProvider().stream([{"role": "user", "content": "x"}], "sys")) == "Tez javob"


def test_gemini_default_model_order(monkeypatch):
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_FALLBACK_MODELS", raising=False)
    assert svc.GeminiProvider().models == ["gemini-flash-lite-latest", "gemini-flash-latest", "gemini-2.5-flash"]
