import hmac

from flask import Blueprint, abort, current_app, request

from ..extensions import csrf, limiter
from ..services import telegram as svc

bp = Blueprint("telegram", __name__)


@bp.post("/webhook")
@csrf.exempt
@limiter.limit("120 per minute")
def webhook():
    expected = svc.secret()
    got = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not svc.token() or not expected or not hmac.compare_digest(got, expected):
        abort(404)  # do not reveal that the endpoint exists
    update = request.get_json(silent=True) or {}
    try:
        svc.handle_update(update)
    except Exception:  # noqa: BLE001 - always answer 200 so Telegram does not retry forever
        current_app.logger.exception("telegram: failed to handle update")
    return {"ok": True}
