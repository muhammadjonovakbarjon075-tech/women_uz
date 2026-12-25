"""Ovozli boshqaruv endpoints: speech -> command, text -> command, text -> speech (optional)."""
from flask import Blueprint, Response, jsonify, request, url_for

from ..extensions import limiter, user_or_ip
from ..i18n import current_language, t
from ..services import ValidationError
from ..services import voice as svc

bp = Blueprint("voice", __name__)


def _error(code: str, status: int = 400):
    return jsonify({"error": t("voice.err_" + code)}), status


@bp.post("/")
@limiter.limit("40 per hour", key_func=user_or_ip)
def speech():
    upload = request.files.get("audio")
    if upload is None:
        return _error("format")
    audio = upload.read(svc.AUDIO_MAX_BYTES + 1)
    try:
        text = svc.transcribe(audio, upload.mimetype, current_language())
    except ValidationError as exc:
        return _error("size" if "size" in next(iter(exc.errors.values())) else "format")
    except svc.VoiceError as exc:
        return _error("not_configured" if exc.code == "not_configured" else "unavailable", 503)
    finally:
        del audio  # nothing is kept
    if not text:
        return jsonify({"action": "none", "text": ""})
    return jsonify(svc.handle(text, request.form.get("page", ""), url_for))


@bp.post("/matn")
@limiter.limit("60 per hour", key_func=user_or_ip)
def text_command():
    return jsonify(svc.handle(request.form.get("text", ""), request.form.get("page", ""), url_for))


@bp.post("/oqish")
@limiter.limit("60 per hour", key_func=user_or_ip)
def read_aloud():
    try:
        mp3 = svc.speak(request.form.get("text", ""), current_language())
    except ValidationError:
        return _error("text")
    except svc.VoiceError:
        return _error("tts", 404)
    resp = Response(mp3, mimetype="audio/mpeg")
    resp.headers["Cache-Control"] = "no-store"
    return resp
