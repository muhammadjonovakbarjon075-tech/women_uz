"""MIRRA serveri (Python / Flask): usta <-> mijoz real vaqtli suhbat, kirish, to'lovlar, admin, parvarish.

Imkoniyatlar: matn, rasm (ko'zgudan surat), "obraz kartasi", band qilish taklifi (usta vaqt/narx taklif qiladi,
mijoz tasdiqlaydi), "yozmoqda…" ko'rsatkichi, o'qildi belgisi, onlayn holat, o'qilmaganlar soni.
Sayt (dist/) ham shu server orqali beriladi — alohida Node.js kerak emas.
"""
import hashlib
import hmac
import json
import os
import re
import secrets
import shutil
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone

from flask import Flask, Response, g, request
from simple_websocket import ConnectionClosed, Server as WsServer
from werkzeug.exceptions import HTTPException
from werkzeug.security import safe_join

from . import payments, salon, telegram, youtube
from .db import Database, HttpError, now_ms
from .i18n import NOTE, fmt_sum, lang_of_header, tr
from .push import init_push, send_push
from .sms import send_sms, sms_configured

ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(ROOT)

# Xavfsizlik sarlavhalari: CSP, clickjacking, MIME-sniffing, kamera faqat o'z saytimizda
CSP = "; ".join([
    "default-src 'self'",
    "script-src 'self' 'wasm-unsafe-eval'",  # MediaPipe WebAssembly
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
    "font-src 'self' https://fonts.gstatic.com",
    "img-src 'self' data: blob: https://i.ytimg.com",
    "media-src 'self' blob: mediastream:",
    "connect-src 'self'",
    "worker-src 'self' blob:",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
])
MIME = {
    ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json",
    ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml",
    ".wasm": "application/wasm", ".tflite": "application/octet-stream", ".task": "application/octet-stream",
    ".webmanifest": "application/manifest+json", ".ico": "image/x-icon", ".woff2": "font/woff2",
}

GENERIC_ERROR = "Xatolik yuz berdi. Qayta urinib ko'ring."
BOOKING_PAST = "O'tib ketgan sanaga yozib bo'lmaydi."
BOOKING_BUSY_MASTER = "Bu vaqtda sizda boshqa tasdiqlangan yozilish bor."
BOOKING_BUSY_CLIENT = "Afsuski, bu vaqt band bo'lib qoldi. Ustadan boshqa vaqt so'rang."
CONSENT_REQUIRED = "Davom etish uchun maxfiylik siyosatiga rozilik bering."
MASTER_NOT_FOUND = "Bu raqam ustalar ro'yxatida yo'q. Salon administratoriga murojaat qiling."
UPLOAD_RE = re.compile(r"^/uploads/[\w-]+\.(png|jpg|webp)$")
NAME_RE = re.compile(r"^[\w-]+\.(png|jpg|webp)$")
KINDS = {"text", "image", "look", "booking"}


# ------------------------------------------------------------------ JS bilan bir xil yordamchilar
def js_str(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def js_number(v):
    """JS'dagi Number(v) || 0 kabi: noto'g'ri qiymat -> 0."""
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, (int, float)):
        n = float(v)
    elif isinstance(v, str):
        try:
            n = float(v.strip()) if v.strip() else 0.0
        except ValueError:
            return 0
    else:
        return 0
    if n != n or n in (float("inf"), float("-inf")):
        return 0
    return int(n) if n.is_integer() else n


def clean(s, max_len):
    """Boshqaruv belgilarini olib tashlaydi, bo'sh joylarni qirqadi, uzunlikni cheklaydi."""
    return re.sub(r"[\x00-\x1f]", " ", js_str(s)).strip()[:max_len]


def norm_phone(raw):
    """Telefonni bir xil ko'rinishga keltirish: "90 123 45 67", "998901234567" -> "+998901234567"."""
    d = re.sub(r"\D", "", js_str(raw))
    if len(d) == 9:
        d = "998" + d
    return "+" + d if d else ""


def tashkent_today():
    return (datetime.now(timezone.utc) + timedelta(hours=5)).strftime("%Y-%m-%d")  # UTC+5


def image_type(buf):
    """Rasm turi magic-bytes bo'yicha (kengaytmaga ishonmaymiz)."""
    if buf[:4] == b"\x89PNG":
        return "png"
    if buf[:3] == b"\xff\xd8\xff":
        return "jpg"
    if buf[:4] == b"RIFF" and buf[8:12] == b"WEBP":
        return "webp"
    return None


def safe_equal(a, b):
    h = lambda x: hashlib.sha256(str(x).encode()).digest()  # noqa: E731
    return hmac.compare_digest(h(a), h(b))


class TooLarge(Exception):
    pass


class BadJson(Exception):
    pass


class RateLimiter:
    """Oddiy xotiradagi rate-limit (bitta server nusxasi uchun yetarli)."""

    def __init__(self):
        self.buckets = {}
        self.lock = threading.Lock()

    def ok(self, key, max_n, window_ms):
        now = now_ms()
        with self.lock:
            if len(self.buckets) > 10_000:
                self.buckets = {k: b for k, b in self.buckets.items() if now <= b[1]}
            n, reset = self.buckets.get(key, (0, now + window_ms))
            if now > reset:
                n, reset = 0, now + window_ms
            n += 1
            self.buckets[key] = (n, reset)
            return n <= max_n


class Conn:
    """Bitta WebSocket ulanishi: turli oqimlardan yuborish xavfsiz bo'lsin deb qulf bilan.

    Ulanish handshake'dan OLDIN ro'yxatga olinadi: shu oraliqda kelgan xabarlar navbatda turadi
    va handshake tugashi bilan yuboriladi — hech bir xabar yo'qolmaydi."""

    def __init__(self):
        self.ws = None
        self.pending = []
        self.closing = None
        self.lock = threading.Lock()

    def attach(self, ws):
        with self.lock:
            self.ws = ws
            pending, self.pending = self.pending, []
            for data in pending:
                try:
                    ws.send(data)
                except Exception:  # noqa: BLE001
                    break
            closing = self.closing
        if closing:
            self.close(*closing)

    def send(self, data):
        try:
            with self.lock:
                if self.ws is None:
                    self.pending.append(data)
                else:
                    self.ws.send(data)
        except Exception:  # noqa: BLE001 — uzilgan ulanish
            pass

    def close(self, code, reason):
        with self.lock:
            ws = self.ws
            if ws is None:
                self.closing = (code, reason)
                return
        try:
            ws.close(reason=code, message=reason)
        except Exception:  # noqa: BLE001
            pass


def create_app():
    env = os.environ.get
    prod = env("NODE_ENV") == "production" or env("FLASK_ENV") == "production" or env("MIRRA_ENV") == "production"
    port = int(env("PORT") or 8787)
    dist = env("DIST_DIR") or os.path.join(PROJECT, "dist")
    uploads = env("UPLOADS_DIR") or os.path.join(PROJECT, "data", "uploads")
    os.makedirs(uploads, exist_ok=True)
    data_dir = os.path.join(PROJECT, "data")
    os.makedirs(data_dir, exist_ok=True)
    # DEMO_MODE=1: SMS ulanmagan bo'lsa ham kirish kodi ekranda ko'rsatiladi (taqdimot uchun)
    dev_otp = not sms_configured() and (not prod or env("DEMO_MODE") == "1")
    public_url = (env("PUBLIC_URL") or f"http://localhost:{port}").rstrip("/")

    db = Database(env("DB_PATH") or os.path.join(data_dir, "mirra.db"))
    vapid_public = init_push(env("VAPID_FILE") or os.path.join(data_dir, "vapid.json"))
    otp_secret = env("OTP_SECRET") or secrets.token_hex(16)
    yt_key = env("YOUTUBE_API_KEY") or ""
    admin_code = env("ADMIN_CODE") or "mirra-admin"
    if not env("ADMIN_CODE"):
        print('⚠  ADMIN_CODE o\'rnatilmagan — "mirra-admin" ishlatilmoqda. Internetga chiqarishdan oldin albatta o\'zgartiring!')

    app = Flask(__name__, static_folder=None)
    ws_options = {"ping_interval": 25, "max_message_size": 64 * 1024}
    limiter = RateLimiter()
    admin_attempts = {}
    admin_lock = threading.Lock()

    # userId -> set[Conn] (bir foydalanuvchi bir nechta qurilmada bo'lishi mumkin)
    online = {}
    online_lock = threading.Lock()

    def is_online(uid):
        with online_lock:
            return bool(online.get(uid))

    def conns_of(uid):
        with online_lock:
            return list(online.get(uid, ()))

    def send_to(uid, msg):
        data = json.dumps(msg, ensure_ascii=False)
        for c in conns_of(uid):
            c.send(data)

    # ------------------------------------------------------------ javob yordamchilari
    def security_headers(resp):
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        resp.headers["Permissions-Policy"] = "camera=(self), microphone=(), geolocation=(), payment=()"
        resp.headers["X-Frame-Options"] = "DENY"
        if prod:
            resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return resp

    app.after_request(security_headers)

    def jres(code, data):
        if isinstance(data, dict) and isinstance(data.get("error"), str) and getattr(g, "lang", "uz") == "ru":
            data = {**data, "error": tr(data["error"], "ru")}
        return Response(json.dumps(data, ensure_ascii=False), status=code,
                        headers={"content-type": "application/json; charset=utf-8", "cache-control": "no-store"})

    def read_body(limit):
        cl = request.content_length
        if cl is not None and cl > limit:
            raise TooLarge()
        data = request.stream.read(limit + 1)
        if len(data) > limit:
            raise TooLarge()
        return data

    def read_json(limit=10_000):
        raw = read_body(limit)
        if not raw.strip():
            return {}
        try:
            return json.loads(raw)
        except (ValueError, UnicodeDecodeError):
            raise BadJson() from None

    def jdict(limit=10_000):
        b = read_json(limit)
        return b if isinstance(b, dict) else {}

    def bearer():
        return re.sub(r"(?i)^Bearer\s+", "", request.headers.get("authorization", "")) or None

    def auth_user(token):
        return db.user_by_token(token) if token else None

    def otp_hash(phone, code):
        return hashlib.sha256(f"{otp_secret}:{phone}:{code}".encode()).hexdigest()

    trust_proxy = os.environ.get("TRUST_PROXY") == "1" or (os.environ.get("TRUST_PROXY") != "0" and bool(os.environ.get("RENDER")))

    def ip():
        """Haqiqiy mijoz IP (proksi ortida — proksi qo'shgan oxirgi manzil)."""
        if trust_proxy:
            tc = (request.headers.get("true-client-ip") or "").strip()
            if tc:
                return tc[:64]
            xff = [x.strip() for x in (request.headers.get("x-forwarded-for") or "").split(",") if x.strip()]
            if xff:
                return xff[-1][:64]
        return request.remote_addr or "?"

    def remove_uploads(urls):
        """Suhbatlar o'chirilganda — ulardagi rasmlarni diskdan ham o'chiramiz."""
        for u in urls or []:
            name = os.path.basename(str(u))
            if NAME_RE.match(name):
                try:
                    os.unlink(os.path.join(uploads, name))
                except OSError:
                    pass

    def finish_login(role, phone, name, specialty, tg_chat_id=None):
        user = db.upsert_user(role, phone, name, specialty)
        db.set_lang(user["id"], g.lang)
        if tg_chat_id:
            db.set_telegram(user["id"], tg_chat_id)
        db.set_consent(user["id"])  # rozilik login boshlanishida tekshirilgan
        token = secrets.token_hex(24)
        db.create_session(token, user["id"])
        return jres(200, {"user": user, "token": token})

    def serve_file(path, cache="no-cache"):
        try:
            with open(path, "rb") as f:
                data = f.read()
        except OSError:
            return jres(404, {"error": "not_found"})
        typ = MIME.get(os.path.splitext(path)[1].lower(), "application/octet-stream")
        headers = {"content-type": typ, "cache-control": cache}
        if typ.startswith("text/html"):
            headers["content-security-policy"] = CSP
        return Response(data, status=200, headers=headers)

    # ------------------------------------------------------------ bildirishnomalar (bepul: Web Push + Telegram)
    def notify_offline(user_id, from_name, kind, body, conv_id):
        def work():
            L = NOTE.get(db.lang_of(user_id), NOTE["uz"])
            text = L[kind] if kind in ("image", "look", "booking") else (body or "")[:120]
            for sub in db.push_subs(user_id):
                if send_push(sub, {"title": from_name, "body": text, "url": "/#chat", "tag": conv_id}) == "gone":
                    db.push_delete(sub["endpoint"])
            chat = db.telegram_of(user_id)
            if chat and telegram.telegram_configured():
                telegram.tg_send(chat, f"💬 <b>{telegram.tg_escape(from_name)}</b>: {telegram.tg_escape(text)}\n\n{public_url}/#chat")
        threading.Thread(target=work, daemon=True).start()

    def on_paid(order):
        """To'lov tasdiqlanganda: band qilish kartasini yangilaymiz va ustaga xabar beramiz."""
        booking = db.message(order["booking_id"])
        if not booking:
            return
        meta = {**(booking["meta"] or {}), "payment": {"status": "paid", "amount": order["amount"], "provider": order["provider"], "at": order["paid_at"]}}
        updated = db.update_meta(booking["id"], meta)
        for uid in (order["client_id"], order["master_id"]):
            send_to(uid, {"type": "message_update", "message": updated})
        if not is_online(order["master_id"]):
            L = NOTE.get(db.lang_of(order["master_id"]), NOTE["uz"])
            client = db.user(order["client_id"])
            notify_offline(order["master_id"], client["name"] if client else L["client"], "text",
                           L["paid"](fmt_sum(order["amount"])), booking["conv_id"])

    payme = payments.make_payme(db, on_paid)
    click = payments.make_click(db, on_paid)

    # ------------------------------------------------------------ HTTP marshrutlar
    @app.before_request
    def set_lang():
        g.lang = lang_of_header(request.headers.get("x-lang"))

    @app.errorhandler(Exception)
    def on_error(e):
        if isinstance(e, TooLarge):
            return jres(413, {"error": "Fayl juda katta (6 MB gacha)"})
        if isinstance(e, BadJson):
            return jres(400, {"error": "bad_json"})
        if isinstance(e, HttpError):
            return jres(e.status, {"error": e.message})
        if isinstance(e, HTTPException):
            if e.code == 405:
                return jres(404, {"error": "not_found"})
            return jres(e.code or 500, {"error": "not_found" if e.code == 404 else "bad_request"})
        app.logger.exception(e)
        return jres(500, {"error": "server_error"})

    ALL = ["GET", "POST", "PATCH", "DELETE", "PUT"]

    @app.route("/", defaults={"p": ""}, methods=ALL)
    @app.route("/<path:p>", methods=ALL)
    def dispatch(p):
        p = "/" + p
        m = request.method
        q = request.args

        # ================= KIRISH =================
        if m == "GET" and p == "/api/auth/methods":
            return jres(200, {"telegram": telegram.telegram_configured(), "bot": telegram.bot_username(),
                              "sms": sms_configured() or dev_otp, "dev": dev_otp})

        # 1-qadam: SMS kod so'rash
        if m == "POST" and p == "/api/auth/request":
            b = jdict()
            if b.get("consent") is not True:
                return jres(400, {"error": CONSENT_REQUIRED})
            role = "master" if b.get("role") == "master" else "client"
            phone = norm_phone(clean(b.get("phone"), 20))
            if not re.fullmatch(r"\+998\d{9}", phone):
                return jres(400, {"error": "Telefon raqamini +998 XX XXX XX XX ko'rinishida kiriting"})
            if not sms_configured() and not dev_otp:
                return jres(503, {"error": "SMS xizmati sozlanmagan. Telegram orqali kiring."})
            if role == "master" and not db.master_exists(phone):
                return jres(403, {"error": MASTER_NOT_FOUND})
            if not limiter.ok(f"otp-ip:{ip()}", 10, 3600_000):
                return jres(429, {"error": "Juda ko'p so'rov. Birozdan keyin urinib ko'ring."})
            prev = db.otp_get(phone, role)
            if prev and now_ms() - prev["created_at"] < 60_000:
                return jres(429, {"error": "Kodni qayta so'rash uchun 1 daqiqa kuting",
                                  "retryIn": -(-(60_000 - (now_ms() - prev["created_at"])) // 1000)})
            code = str(secrets.randbelow(900000) + 100000)
            db.otp_save(phone, role, otp_hash(phone, code), 5 * 60_000)
            try:
                if sms_configured():
                    send_sms(phone, f"MIRRA: tasdiqlash kodingiz {code}. Kodni hech kimga bermang.")
            except Exception as e:  # noqa: BLE001
                print(e)
                return jres(502, {"error": "SMS yuborib bo'lmadi. Telegram orqali kirib ko'ring."})
            return jres(200, {"ok": True, **({"devCode": code} if dev_otp else {})})

        # 2-qadam: kodni tekshirish
        if m == "POST" and p == "/api/auth/verify":
            b = jdict()
            role = "master" if b.get("role") == "master" else "client"
            phone = norm_phone(clean(b.get("phone"), 20))
            rec = db.otp_get(phone, role)
            if not rec or rec["expires_at"] < now_ms():
                return jres(400, {"error": "Kod eskirgan. Yangi kod so'rang."})
            if rec["attempts"] >= 5:
                db.otp_delete(phone, role)
                return jres(429, {"error": "Urinishlar tugadi. Yangi kod so'rang."})
            if not safe_equal(otp_hash(phone, js_str(b.get("code")).strip()), rec["code_hash"]):
                db.otp_attempt(phone, role)
                return jres(400, {"error": f"Kod noto'g'ri. Yana {4 - rec['attempts']} ta urinish qoldi."})
            db.otp_delete(phone, role)
            return finish_login(role, phone, clean(b.get("name"), 60), clean(b.get("specialty"), 80))

        # Telegram orqali kirish (bepul)
        if m == "POST" and p == "/api/auth/telegram/start":
            if not telegram.telegram_configured():
                return jres(503, {"error": "Telegram bot sozlanmagan"})
            b = jdict()
            if b.get("consent") is not True:
                return jres(400, {"error": CONSENT_REQUIRED})
            if not limiter.ok(f"tg-ip:{ip()}", 20, 3600_000):
                return jres(429, {"error": "Juda ko'p so'rov"})
            nonce = secrets.token_hex(12)
            db.nonce_create(nonce, "master" if b.get("role") == "master" else "client",
                            clean(b.get("name"), 60), clean(b.get("specialty"), 80), 10 * 60_000)
            return jres(200, {"nonce": nonce, "url": f"https://t.me/{telegram.bot_username()}?start={nonce}"})

        if m == "GET" and p == "/api/auth/telegram/poll":
            n = db.nonce_get(str(q.get("nonce", "")))
            if not n:
                return jres(410, {"error": "Havola eskirgan. Qaytadan urinib ko'ring."})
            if not n["phone"]:
                return jres(202, {"pending": True})
            db.nonce_delete(n["nonce"])
            if n["role"] == "master" and not db.master_exists(n["phone"]):
                return jres(403, {"error": MASTER_NOT_FOUND})
            return finish_login(n["role"], n["phone"], n["name"], n["specialty"], n["tg_chat_id"])

        # ================= TO'LOV TIZIMLARI (tashqi serverlardan callback'lar) =================
        if m == "POST" and p == "/api/payments/payme":
            try:
                body = json.loads(read_body(20_000))
            except (ValueError, UnicodeDecodeError):
                return jres(200, {"error": {"code": -32700, "message": {"uz": "JSON xato", "ru": "Ошибка парсинга", "en": "Parse error"}}, "id": None})
            return jres(200, payme(request.headers.get("authorization"), body))

        cm = re.fullmatch(r"/api/payments/click/(prepare|complete)", p)
        if m == "POST" and cm:
            raw = read_body(20_000).decode("utf-8", "replace")
            if "json" in request.headers.get("content-type", ""):
                try:
                    f = json.loads(raw or "{}")
                except ValueError:
                    raise BadJson() from None
                f = f if isinstance(f, dict) else {}
            else:
                from urllib.parse import parse_qsl
                f = dict(parse_qsl(raw, keep_blank_values=True))
            return jres(200, click(cm.group(1), f))

        if m == "GET" and p == "/api/payments/config":
            c = payments.payment_config()
            return jres(200, {"payme": c["payme"], "click": c["click"], "depositPercent": c["depositPercent"]})

        # --- Parvarish moduli (ochiq)
        if m == "GET" and p == "/api/care":
            videos = [{**v, "score": youtube.usefulness(v)} for v in db.care_videos()]
            by_topic = {t: sorted([v for v in videos if v["topic"] == t], key=lambda v: (-v["pinned"], -v["score"]))
                        for t in youtube.TOPICS}
            return jres(200, {"topics": youtube.TOPICS, "videos": by_topic, "live": bool(yt_key)})

        # --- Navbat: xizmatlar, bo'sh vaqtlar, jadval (ochiq — ismlar faqat tegishli odamga)
        if m == "GET" and p == "/api/services":
            return jres(200, {"services": salon.SERVICES, "hours": salon.work_hours(), "today": salon.tashkent_now()["date"]})
        if m == "GET" and p == "/api/slots":
            master = db.user(q.get("masterId") or "")
            date = q.get("date")
            service = salon.service_by_id(q.get("service"))
            if not master or master["role"] != "master":
                return jres(404, {"error": "Usta topilmadi"})
            if not salon.is_date(date):
                return jres(400, {"error": "Sana yoki vaqt noto'g'ri"})
            duration = service["duration"] if service else 60
            return jres(200, {"date": date, "duration": duration,
                              "slots": salon.day_slots(date, duration, db.day_bookings(master["id"], date))})
        if m == "GET" and p == "/api/schedule":
            me = auth_user(bearer())
            today = salon.tashkent_now()["date"]
            frm = q.get("from") if salon.is_date(q.get("from")) else today
            try:
                days = min(14, max(1, int(q.get("days") or 7)))
            except ValueError:
                days = 7
            to = salon.add_days(frm, days - 1)
            mf = q.get("masterId")
            items = []
            for r in db.schedule_range(frm, to):
                if mf and r["master_id"] != mf:
                    continue
                mine = bool(me) and me["id"] in (r["client_id"], r["master_id"])
                show_name = bool(me) and (me["role"] == "admin" or r["master_id"] == me["id"])
                items.append({
                    "id": r["id"], "masterId": r["master_id"], "date": r["meta"].get("date"), "time": r["meta"].get("time"),
                    "duration": salon._dur(r["meta"].get("duration")),
                    "service": r["meta"].get("service") if mine or (me and me["role"] == "admin") else None,
                    "client": r["client_name"] if show_name else None,
                    "mine": mine,
                })
            masters = [{"id": x["id"], "name": x["name"], "specialty": x["specialty"]} for x in db.masters()]
            return jres(200, {"from": frm, "to": to, "days": [salon.add_days(frm, i) for i in range(days)],
                              "hours": salon.work_hours(), "masters": masters, "items": items})
        # --- Portfolio: ustalar ishlari fasonlar bo'yicha (ochiq)
        if m == "GET" and p == "/api/portfolio":
            category, style = q.get("category"), q.get("style")
            if category and category not in salon.STYLES:
                return jres(400, {"error": "Bo'lim yoki fason noto'g'ri"})
            items = db.portfolio_list(category or None, style or None, q.get("masterId") or None, 40)
            return jres(200, {"items": items, "styles": salon.STYLES})

        # --- Admin kirish (maxfiy kod bilan)
        if m == "POST" and p == "/api/admin/login":
            with admin_lock:
                att = admin_attempts.get(ip(), {"n": 0, "until": 0})
            if att["until"] > now_ms():
                return jres(429, {"error": "Juda ko'p urinish. 15 daqiqadan keyin qayta urinib ko'ring."})
            b = jdict(2_000)
            time.sleep(0.4)  # kod tanlashni sekinlashtirish
            if not isinstance(b.get("code"), str) or not safe_equal(b["code"], admin_code):
                with admin_lock:
                    att["n"] += 1
                    if att["n"] >= 8:
                        att["until"] = now_ms() + 15 * 60_000
                        att["n"] = 0
                    admin_attempts[ip()] = att
                return jres(401, {"error": "Kod noto'g'ri"})
            with admin_lock:
                admin_attempts.pop(ip(), None)
            user = db.ensure_admin()
            token = secrets.token_hex(24)
            db.create_session(token, user["id"])
            return jres(200, {"user": user, "token": token})

        if p.startswith("/api/admin/"):
            me = auth_user(bearer())
            if not me or me["role"] != "admin":
                return jres(403, {"error": "forbidden"})
            return admin_route(m, p, q)

        if p.startswith("/api/"):
            me = auth_user(bearer())
            if not me:
                return jres(401, {"error": "unauthorized"})
            if request.headers.get("x-lang") and me["lang"] != g.lang:
                db.set_lang(me["id"], g.lang)  # bildirishnomalar shu tilda keladi
            return user_route(me, m, p, q)

        if m == "GET" and p.startswith("/uploads/"):
            name = os.path.basename(p)
            if not NAME_RE.match(name):
                return jres(404, {"error": "not_found"})
            return serve_file(os.path.join(uploads, name), "public, max-age=31536000, immutable")

        # Tayyor sayt (dist/) ni beramiz
        if m == "GET" and os.path.isdir(dist):
            if p in ("/admin", "/admin/"):
                return serve_file(os.path.join(dist, "admin.html"))
            if p in ("/privacy", "/privacy/"):
                return serve_file(os.path.join(dist, "privacy.html"))
            rel = p.lstrip("/")
            file = safe_join(dist, rel) if rel else None
            if file and os.path.isfile(file):
                # Xeshli fayllar va AI modellar o'zgarmaydi — uzoq kesh; HTML va sw.js — har doim yangi
                immutable = re.match(r"^/(assets|models|wasm)/", p)
                return serve_file(file, "public, max-age=31536000, immutable" if immutable else "no-cache")
            return serve_file(os.path.join(dist, "index.html"))
        return jres(404, {"error": "not_found"})

    def user_route(me, m, p, q):
        if m == "GET" and p == "/api/me":
            return jres(200, {"user": me, "telegram": bool(db.telegram_of(me["id"]))})

        # Yaqin yozilishlar (usta: kimlar keladi; mijoz: qachon boradi)
        if m == "GET" and p == "/api/bookings":
            return jres(200, {"bookings": db.upcoming_bookings(me["id"], tashkent_today())})

        # Hisobni butunlay o'chirish (shaxsiy ma'lumotlarni o'chirish huquqi)
        if m == "DELETE" and p == "/api/me":
            if me["role"] == "admin":
                return jres(400, {"error": "Admin hisobini o'chirib bo'lmaydi"})
            for c in conns_of(me["id"]):
                c.close(4001, "deleted")
            remove_uploads(db.delete_user(me["id"]))
            return jres(200, {"ok": True})

        # Web Push obunasi
        if m == "GET" and p == "/api/push/key":
            return jres(200, {"key": vapid_public})
        if m == "POST" and p == "/api/push/subscribe":
            sub = jdict()
            keys = sub.get("keys") if isinstance(sub.get("keys"), dict) else {}
            ep = sub.get("endpoint")
            if not isinstance(ep, str) or not ep.startswith("https://") or not keys.get("p256dh") or not keys.get("auth"):
                return jres(400, {"error": "bad_subscription"})
            db.push_save(me["id"], {"endpoint": ep[:1000], "keys": {"p256dh": js_str(keys["p256dh"])[:200], "auth": js_str(keys["auth"])[:100]}})
            return jres(200, {"ok": True})

        # Oldindan to'lov uchun buyurtma
        if m == "POST" and p == "/api/orders":
            b = jdict()
            provider = "click" if b.get("provider") == "click" else "payme"
            if not payments.payment_config()[provider]:
                return jres(400, {"error": "Bu to'lov tizimi hali ulanmagan"})
            booking = db.message(js_str(b.get("bookingId")))
            conv = booking and db.conversation(booking["conv_id"])
            if not conv or booking["kind"] != "booking" or conv["client_id"] != me["id"]:
                return jres(404, {"error": "Band qilish topilmadi"})
            meta = booking["meta"] or {}
            if meta.get("status") != "accepted":
                return jres(400, {"error": "Avval band qilishni tasdiqlang"})
            if not meta.get("price"):
                return jres(400, {"error": "Narx ko'rsatilmagan"})
            order = db.order_for_booking(booking["id"])
            if order and order["status"] == "paid":
                return jres(409, {"error": "Allaqachon to'langan"})
            if not order:
                order = db.create_order(booking["id"], conv["client_id"], conv["master_id"], payments.deposit_amount(meta["price"]))
            return jres(200, {"order": {"id": order["id"], "amount": order["amount"]},
                              "url": payments.payment_url(provider, order, f"{public_url}/#chat")})

        # ---- Onlayn navbat: bo'sh bo'lsa — darhol tasdiqlanadi, band bo'lsa — bo'sh vaqtlar qaytadi
        if m == "POST" and p == "/api/appointments":
            if me["role"] != "client":
                return jres(403, {"error": "Faqat mijoz navbatga yoziladi"})
            if not limiter.ok(f"appt:{me['id']}", 12, 3600_000):
                return jres(429, {"error": "Juda ko'p so'rov. Birozdan keyin urinib ko'ring."})
            b = jdict()
            master = db.user(js_str(b.get("masterId")))
            if not master or master["role"] != "master":
                return jres(404, {"error": "Usta topilmadi"})
            service = salon.service_by_id(b.get("service"))
            if not service:
                return jres(400, {"error": "Xizmatni tanlang"})
            date, tm = js_str(b.get("date")), js_str(b.get("time"))
            if not salon.is_date(date) or not salon.is_time(tm):
                return jres(400, {"error": "Sana yoki vaqt noto'g'ri"})
            now = salon.tashkent_now()
            if date < now["date"] or (date == now["date"] and salon.to_min(tm) < now["minute"] + 30):
                return jres(400, {"error": "Bu vaqt allaqachon o'tib ketgan"})
            if date > salon.add_days(now["date"], 60):
                return jres(400, {"error": "Juda uzoq sana (60 kungacha)"})
            hours = salon.work_hours()
            st, hs = salon.to_min(tm), salon.to_min(hours["start"])
            if st < hs or st + service["duration"] > salon.to_min(hours["end"]) or (st - hs) % hours["step"]:
                return jres(400, {"error": "Bu vaqt ish vaqtiga to'g'ri kelmaydi"})
            with db.lock:  # tekshiruv va yozish bitta qulf ostida — ikki kishi bir vaqtni ololmaydi
                if db.booking_conflict(master["id"], date, tm, service["duration"]):
                    free = [x["time"] for x in salon.day_slots(date, service["duration"], db.day_bookings(master["id"], date), hours) if x["free"]]
                    return jres(409, {"error": "Bu vaqt band", "free": free})
                conv = db.open_conversation(me["id"], master["id"])
                msg = db.add_message(conv["id"], me["id"], "booking", clean(b.get("note"), 300), {
                    "date": date, "time": tm, "service": service["name"], "serviceId": service["id"],
                    "duration": service["duration"], "price": 0, "status": "accepted", "self": True}, None)
            send_to(me["id"], {"type": "message", "message": msg})
            send_to(master["id"], {"type": "message", "message": msg})
            if not is_online(master["id"]):
                L = NOTE.get(db.lang_of(master["id"]), NOTE["uz"])
                notify_offline(master["id"], me["name"], "text", L["appointment"](date, tm, service["name"]), conv["id"])
            return jres(200, {"ok": True, "booking": msg, "conversation": conv})
        cm = re.fullmatch(r"/api/appointments/([\w-]+)/cancel", p)
        if m == "POST" and cm:
            msg = db.message(cm.group(1))
            c = msg and db.conversation(msg["conv_id"])
            if not c or msg["kind"] != "booking" or me["id"] not in (c["client_id"], c["master_id"]):
                return jres(404, {"error": "Band qilish topilmadi"})
            meta = msg["meta"] or {}
            if meta.get("status") not in ("accepted", "pending"):
                return jres(400, {"error": "Band qilish topilmadi"})
            if str(meta.get("date")) < salon.tashkent_now()["date"]:
                return jres(400, {"error": "Bu vaqt allaqachon o'tib ketgan"})
            if (meta.get("payment") or {}).get("status") == "paid":
                return jres(400, {"error": "Oldindan to'langan yozilishni salon administratori orqali bekor qiling."})
            updated = db.update_meta(msg["id"], {**meta, "status": "cancelled", "cancelledBy": me["role"]})
            other = c["master_id"] if c["client_id"] == me["id"] else c["client_id"]
            send_to(me["id"], {"type": "message_update", "message": updated})
            send_to(other, {"type": "message_update", "message": updated})
            if not is_online(other):
                L = NOTE.get(db.lang_of(other), NOTE["uz"])
                notify_offline(other, me["name"], "text", L["cancelled"](meta.get("date"), meta.get("time")), c["id"])
            return jres(200, {"ok": True, "booking": updated})

        # ---- Portfolio: usta o'z ishini fasonga biriktiradi
        if m == "POST" and p == "/api/portfolio":
            if me["role"] != "master":
                return jres(403, {"error": "Faqat usta ish qo'sha oladi"})
            b = jdict()
            category, style = js_str(b.get("category")), js_str(b.get("style"))
            if style not in salon.STYLES.get(category, []):
                return jres(400, {"error": "Bo'lim yoki fason noto'g'ri"})
            image = js_str(b.get("image"))
            if not UPLOAD_RE.match(image) or not os.path.isfile(os.path.join(uploads, os.path.basename(image))):
                return jres(400, {"error": "Rasm topilmadi"})
            if db.portfolio_count(me["id"]) >= 60:
                return jres(400, {"error": "Portfolio to'ldi (60 ta ishgacha)"})
            # O'z nusxamiz: portfoliodan o'chirilganda suhbatdagi asl rasm saqlanib qoladi
            own = image
            if db.upload_in_use(image):
                own = f"/uploads/{uuid.uuid4()}{os.path.splitext(image)[1]}"
                shutil.copyfile(os.path.join(uploads, os.path.basename(image)), os.path.join(uploads, os.path.basename(own)))
            return jres(200, {"item": db.portfolio_add(me["id"], category, style, own, clean(b.get("caption"), 140))})
        pm = re.fullmatch(r"/api/portfolio/([\w-]+)", p)
        if m == "DELETE" and pm:
            item = db.portfolio_get(pm.group(1))
            if not item:
                return jres(404, {"error": "Rasm topilmadi"})
            if item["master_id"] != me["id"] and me["role"] != "admin":
                return jres(403, {"error": "Ruxsat yo'q"})
            db.portfolio_delete(item["id"])
            remove_uploads([item["image"]])
            return jres(200, {"ok": True})

        if m == "GET" and p == "/api/masters":
            return jres(200, {"masters": [{**x, "online": is_online(x["id"])} for x in db.masters()]})

        if m == "GET" and p == "/api/conversations":
            return jres(200, {"conversations": [{**c, "online": is_online(c["other"]["id"]) if c["other"] else False}
                                                for c in db.conversations_for(me)]})

        if m == "POST" and p == "/api/conversations":
            b = jdict(2_000)
            if me["role"] != "client":
                return jres(403, {"error": "Faqat mijoz yangi suhbat ochadi"})
            master = db.user(js_str(b.get("masterId")))
            if not master or master["role"] != "master":
                return jres(404, {"error": "Usta topilmadi"})
            return jres(200, {"conversation": db.open_conversation(me["id"], master["id"])})

        mm = re.fullmatch(r"/api/conversations/([\w-]+)/messages", p)
        if m == "GET" and mm:
            conv = db.conversation(mm.group(1))
            if not conv or me["id"] not in (conv["client_id"], conv["master_id"]):
                return jres(404, {"error": "not_found"})
            before = q.get("before")
            try:
                before = int(float(before)) if before else None
            except ValueError:
                before = None
            return jres(200, {"messages": db.messages(conv["id"], before, 50)})

        if m == "POST" and p == "/api/upload":
            if not limiter.ok(f"upload:{me['id']}", 40, 3600_000):
                return jres(429, {"error": "Juda ko'p rasm yuklandi. Birozdan keyin urinib ko'ring."})
            buf = read_body(6 * 1024 * 1024)
            typ = image_type(buf)
            if not typ:
                return jres(415, {"error": "Faqat PNG, JPEG yoki WEBP rasm"})
            name = f"{uuid.uuid4()}.{typ}"
            with open(os.path.join(uploads, name), "wb") as f:
                f.write(buf)
            return jres(200, {"url": f"/uploads/{name}"})

        return jres(404, {"error": "not_found"})

    def admin_route(m, p, q):
        if m == "GET" and p == "/api/admin/stats":
            with online_lock:
                n_online = len(online)
            return jres(200, {**db.stats(), "online": n_online, "youtube": bool(yt_key)})
        if m == "GET" and p == "/api/admin/users":
            role = "master" if q.get("role") == "master" else "client"
            return jres(200, {"users": [{**u, "online": is_online(u["id"])} for u in db.users(role)]})
        if m == "POST" and p == "/api/admin/masters":
            b = jdict(20_000)
            name, phone = clean(b.get("name"), 60), norm_phone(clean(b.get("phone"), 20))
            if not name or len(phone) < 7:
                return jres(400, {"error": "Ism va telefon kerak"})
            return jres(200, {"user": db.create_master(name, phone, clean(b.get("specialty"), 80), clean(b.get("bio"), 300))})

        um = re.fullmatch(r"/api/admin/users/([\w-]+)", p)
        if um and m == "PATCH":
            b = jdict(20_000)
            rating = None if b.get("rating") is None else max(0, min(5, js_number(b.get("rating"))))
            return jres(200, {"user": db.update_master(
                um.group(1),
                name=clean(b["name"], 60) if b.get("name") else None,
                specialty=clean(b["specialty"], 80) if b.get("specialty") else None,
                bio=clean(b["bio"], 300) if b.get("bio") else None,
                rating=rating)})
        if um and m == "DELETE":
            for c in conns_of(um.group(1)):
                c.close(4001, "deleted")
            remove_uploads(db.delete_user(um.group(1)))
            return jres(200, {"ok": True})
        if m == "GET" and p == "/api/admin/bookings":
            return jres(200, {"bookings": db.bookings()})

        if m == "GET" and p == "/api/admin/care":
            return jres(200, {"topics": youtube.TOPICS, "videos": [{**v, "score": youtube.usefulness(v)} for v in db.care_videos()],
                              "youtube": bool(yt_key)})
        if m == "POST" and p == "/api/admin/care":
            b = jdict(20_000)
            vid = youtube.parse_youtube_id(b.get("url"))
            if not vid:
                return jres(400, {"error": "YouTube havolasi noto'g'ri"})
            if not isinstance(b.get("topic"), str) or b["topic"] not in youtube.TOPICS:
                return jres(400, {"error": "Mavzuni tanlang"})
            stats = None
            if yt_key:
                try:
                    stats = youtube.fetch_video_stats(vid, yt_key)
                except Exception as e:  # noqa: BLE001
                    print("youtube:", e)
            stats = stats or {}
            db.care_upsert({
                "topic": b["topic"], "youtube_id": vid, "source": "manual",
                "title": stats.get("title") or clean(b.get("title"), 200) or "YouTube video",
                "channel": stats.get("channel") or clean(b.get("channel"), 100) or None,
                "views": stats.get("views"), "likes": stats.get("likes"), "comments": stats.get("comments"),
                "published_at": stats.get("published_at"),
            })
            return jres(200, {"ok": True, "withStats": bool(stats)})
        if m == "POST" and p == "/api/admin/care/sync":
            if not yt_key:
                return jres(400, {"error": "YOUTUBE_API_KEY o'rnatilmagan. README dagi yo'riqnomaga qarang."})
            result = {}
            for topic in youtube.TOPICS:
                try:
                    vids = youtube.fetch_topic(topic, yt_key)
                    db.care_clear_api(topic)
                    for v in vids:
                        db.care_upsert(v)
                    result[topic] = len(vids)
                except Exception as e:  # noqa: BLE001
                    result[topic] = f"xato: {e}"
            return jres(200, {"result": result})
        cm = re.fullmatch(r"/api/admin/care/([\w-]+)", p)
        if cm and m == "DELETE":
            db.care_delete(cm.group(1))
            return jres(200, {"ok": True})
        if cm and m == "PATCH":
            b = jdict(20_000)
            db.care_pin(cm.group(1), bool(b.get("pinned")))
            return jres(200, {"ok": True})
        return jres(404, {"error": "not_found"})

    # ------------------------------------------------------------ WebSocket
    def sanitize_look(meta):
        meta = meta if isinstance(meta, dict) else {}
        hexc = lambda v: v if isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v) else None  # noqa: E731
        items = meta.get("items") if isinstance(meta.get("items"), list) else []
        out = {"items": []}
        for it in items[:8]:
            it = it if isinstance(it, dict) else {}
            out["items"].append({"label": clean(it.get("label"), 40), "value": clean(it.get("value"), 120), "color": hexc(it.get("color"))})
        img = js_str(meta.get("image"))
        if UPLOAD_RE.match(img):
            out["image"] = img
        return out

    @app.route("/ws", websocket=True)
    def ws_endpoint():
        me = auth_user(request.args.get("token"))
        conn = Conn()
        first = False
        if me:
            # Avval ro'yxatga olamiz, keyin handshake — oradagi xabarlar navbatda kutadi
            with online_lock:
                first = not online.get(me["id"])
                online.setdefault(me["id"], set()).add(conn)
        ws = None
        try:
            ws = WsServer(request.environ, **ws_options)
            conn.attach(ws)
            if not me:
                ws.close(reason=4001, message="unauthorized")
            else:
                if first:
                    for peer in db.contacts_of(me["id"]):
                        send_to(peer, {"type": "presence", "userId": me["id"], "online": True})
                ws_session(ws, conn, me)
        except ConnectionClosed:
            pass
        finally:
            if me:
                ws_unregister(conn, me)
            if ws is not None:
                try:
                    ws.close()
                except Exception:  # noqa: BLE001
                    pass
        mode = getattr(ws, "mode", None)

        class WebSocketResponse(Response):
            def __call__(self, *args, **kwargs):
                if mode == "gunicorn":
                    raise StopIteration()
                if mode == "werkzeug":
                    return super().__call__(*args, **kwargs)
                return []

        return WebSocketResponse()

    def ws_unregister(conn, me):
        with online_lock:
            s = online.get(me["id"])
            last = False
            if s is not None:
                s.discard(conn)
                if not s:
                    online.pop(me["id"], None)
                    last = True
        if last:
            for peer in db.contacts_of(me["id"]):
                send_to(peer, {"type": "presence", "userId": me["id"], "online": False})

    def ws_session(ws, conn, me):

        # Oddiy rate-limit: 20 xabar, soniyasiga 2 tadan to'ladi
        bucket = {"n": 20.0, "t": time.monotonic()}

        def ws_error(msg, client_id=None):
            out = {"type": "error", "error": tr(msg, db.lang_of(me["id"]))}
            if client_id:
                out["clientId"] = client_id
            conn.send(json.dumps(out, ensure_ascii=False))

        def on_message(raw):
            try:
                ev = json.loads(raw)
            except (ValueError, TypeError):
                return
            if not isinstance(ev, dict):
                return
            conv = db.conversation(ev["convId"]) if isinstance(ev.get("convId"), str) and ev.get("convId") else None
            in_conv = bool(conv and me["id"] in (conv["client_id"], conv["master_id"]))
            other = (conv["master_id"] if conv["client_id"] == me["id"] else conv["client_id"]) if in_conv else None
            typ = ev.get("type")
            client_id = clean(ev.get("clientId"), 40) or None
            md = ev.get("meta") if isinstance(ev.get("meta"), dict) else {}

            if typ == "send" and in_conv:
                t = time.monotonic()
                bucket["n"] = min(20.0, bucket["n"] + (t - bucket["t"]) * 2)
                bucket["t"] = t
                bucket["n"] -= 1
                if bucket["n"] < 0:
                    return ws_error("Juda tez yozyapsiz, biroz kuting", client_id)
                kind = ev.get("kind") if isinstance(ev.get("kind"), str) and ev.get("kind") in KINDS else "text"
                if kind == "booking" and me["role"] != "master":
                    return
                body = clean(ev.get("body"), 2000)
                meta = None
                if kind == "image":
                    u = js_str(md.get("url"))
                    if not UPLOAD_RE.match(u):
                        return
                    meta = {"url": u}
                elif kind == "look":
                    meta = sanitize_look(ev.get("meta"))
                elif kind == "booking":
                    meta = {
                        "date": clean(md.get("date"), 10), "time": clean(md.get("time"), 5),
                        "service": clean(md.get("service"), 80),
                        "price": max(0, min(1_000_000_000, js_number(md.get("price")))),
                        "duration": max(0, min(600, js_number(md.get("duration")))), "status": "pending",
                    }
                    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", meta["date"]) or not re.fullmatch(r"\d{2}:\d{2}", meta["time"]):
                        return
                    if meta["date"] < tashkent_today():
                        return ws_error(BOOKING_PAST, client_id)
                    if db.booking_conflict(conv["master_id"], meta["date"], meta["time"], meta["duration"]):
                        return ws_error(BOOKING_BUSY_MASTER, client_id)
                if not body and kind == "text":
                    return
                msg = db.add_message(conv["id"], me["id"], kind, body, meta, client_id)
                send_to(me["id"], {"type": "message", "message": msg})
                send_to(other, {"type": "message", "message": msg})
                if not is_online(other):
                    notify_offline(other, me["name"], kind, body, conv["id"])

            if typ == "typing" and in_conv:
                send_to(other, {"type": "typing", "convId": conv["id"], "userId": me["id"]})

            if typ == "read" and in_conv:
                at = db.mark_read(conv["id"], me["id"])
                if at:
                    send_to(other, {"type": "read", "convId": conv["id"], "userId": me["id"], "at": at})

            if typ == "booking_reply":
                msg = db.message(ev.get("messageId"))
                c = msg and db.conversation(msg["conv_id"])
                if not c or c["client_id"] != me["id"] or msg["kind"] != "booking" or (msg["meta"] or {}).get("status") != "pending":
                    return
                mt = msg["meta"]
                # Tasdiqlashdan oldin: shu orada ustaning bu vaqti band bo'lib qolmaganmi?
                if ev.get("accept") and db.booking_conflict(c["master_id"], mt.get("date"), mt.get("time"), mt.get("duration"), msg["id"]):
                    return ws_error(BOOKING_BUSY_CLIENT)
                updated = db.update_meta(msg["id"], {**mt, "status": "accepted" if ev.get("accept") else "declined"})
                send_to(c["client_id"], {"type": "message_update", "message": updated})
                send_to(c["master_id"], {"type": "message_update", "message": updated})

        while True:
            raw = ws.receive()
            if raw is None:
                break
            # Har qanday kutilmagan xato faqat shu xabarni rad etadi — server yiqilmaydi
            try:
                on_message(raw)
            except Exception as e:  # noqa: BLE001
                print("ws xatosi:", repr(e))
                ws_error(GENERIC_ERROR)

    # ------------------------------------------------------------ fon vazifalari
    app.extensions["mirra_stop_bot"] = telegram.start_bot(db, norm_phone, public_url)

    def cleanup_loop():
        while True:
            try:
                db.cleanup()
            except Exception as e:  # noqa: BLE001
                print("cleanup:", e)
            time.sleep(6 * 3600)

    threading.Thread(target=cleanup_loop, daemon=True, name="cleanup").start()
    app.extensions["mirra_db"] = db
    app.config["MIRRA_PORT"] = port
    app.config["MIRRA_DIST"] = dist
    return app
