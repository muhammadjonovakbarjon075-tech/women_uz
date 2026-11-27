import json

from flask import Blueprint, Response, abort, redirect, render_template, request, stream_with_context, url_for
from flask_login import current_user, login_required

from ..extensions import db, limiter
from ..i18n import t
from ..models import Conversation
from ..services import ValidationError
from ..services import ai as svc

bp = Blueprint("ai", __name__)


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@bp.get("/")
@login_required
def index():
    conversations = svc.list_conversations(current_user)
    current = None
    conv_id = request.args.get("suhbat", type=int)
    if conv_id:
        current = db.session.get(Conversation, conv_id)
        if current is None or current.user_id != current_user.id:
            abort(404)
    return render_template(
        "ai/index.html", conversations=conversations, current=current,
        enabled=bool(svc.configured_providers()), used=svc.used_today(current_user), limit=svc.daily_limit(),
        max_chars=svc.MAX_INPUT_CHARS,
    )


@bp.post("/api/xabar")
@login_required
@limiter.limit("10 per minute")
def message():
    payload = request.get_json(silent=True) or {}
    try:
        text = svc.clean_message(payload.get("message"))
        svc.check_limit(current_user)
        conv = svc.get_or_create_conversation(current_user, payload.get("conversation_id"), text)
    except ValidationError as exc:
        key = next(iter(exc.errors.values()))
        return {"error": t(key, limit=svc.daily_limit())}, (429 if key == "err.ai_limit" else 400)

    providers = svc.configured_providers()
    if not providers:
        return {"error": t("ai.disabled")}, 503

    # Capture plain values now: the generator below runs after this view returns,
    # when ORM objects are detached from the (already closed) session.
    conv_id, conv_title, user_id = conv.id, conv.title, current_user.id
    svc.save_message(conv_id, user_id, "user", text)
    db.session.refresh(conv)
    history = svc.history_for(conv)
    notes = [t(svc.SENSITIVE_NOTE_KEYS[k]) for k in svc.sensitive_topics(text)]

    @stream_with_context
    def generate():
        yield _sse("meta", {"conversation_id": conv_id, "title": conv_title})
        parts, provider_name, notice = [], None, None
        try:
            for provider_name, chunk in svc.stream_with_fallback(providers, history):
                parts.append(chunk)
                yield _sse("delta", {"text": chunk})
        except svc.AIUnavailable:
            notice = t("ai.unavailable")
        except Exception:  # noqa: BLE001 - provider died mid-answer
            notice = t("ai.cut_off")
        answer = "".join(parts).strip()
        if answer:
            svc.save_message(conv_id, user_id, "assistant", answer, provider_name)
        if notice and not answer:
            yield _sse("error", {"message": notice})
        else:
            yield _sse("done", {"notice": notice, "notes": notes})

    return Response(generate(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@bp.post("/suhbat/<int:conv_id>/ochirish")
@login_required
def delete(conv_id):
    conv = db.session.get(Conversation, conv_id)
    if conv is None or conv.user_id != current_user.id:
        abort(404)
    db.session.delete(conv)
    db.session.commit()
    return redirect(url_for("ai.index"))
