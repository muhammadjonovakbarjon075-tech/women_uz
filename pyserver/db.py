"""SQLite qatlami (Python standart sqlite3). Barcha so'rovlar parametrli (SQL-injection'dan himoya).

Bitta ulanish + qulf: Flask ko'p oqimli rejimda ishlaydi, har bir so'rov qulf ostida bajariladi.
"""
import hashlib
import json
import os
import random
import sqlite3
import threading
import time
import uuid


def now_ms():
    return int(time.time() * 1000)


def hash_token(t):
    """Sessiya tokenlari bazada xesh ko'rinishida saqlanadi: baza sizib chiqsa ham, ular bilan kirib bo'lmaydi."""
    return hashlib.sha256(str(t).encode()).hexdigest()


def to_min(hhmm):
    try:
        h, m = str(hhmm).split(":")[:2]
        return int(h) * 60 + int(m)
    except (ValueError, TypeError):
        return 0


def _num(v, default=60):
    try:
        n = float(v)
    except (TypeError, ValueError):
        return default
    return n if n == n and n else default  # NaN va 0 -> standart


SCHEMA = """
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY,
  role TEXT NOT NULL CHECK (role IN ('client','master','admin')),
  name TEXT NOT NULL,
  phone TEXT NOT NULL,
  specialty TEXT,
  bio TEXT,
  rating REAL,
  is_demo INTEGER DEFAULT 0,
  created_at INTEGER NOT NULL,
  UNIQUE (phone, role)
);
CREATE TABLE IF NOT EXISTS sessions (
  token TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id),
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS conversations (
  id TEXT PRIMARY KEY,
  client_id TEXT NOT NULL REFERENCES users(id),
  master_id TEXT NOT NULL REFERENCES users(id),
  created_at INTEGER NOT NULL,
  UNIQUE (client_id, master_id)
);
CREATE TABLE IF NOT EXISTS messages (
  id TEXT PRIMARY KEY,
  conv_id TEXT NOT NULL REFERENCES conversations(id),
  sender_id TEXT NOT NULL REFERENCES users(id),
  kind TEXT NOT NULL,
  body TEXT NOT NULL DEFAULT '',
  meta TEXT,
  client_id TEXT,
  created_at INTEGER NOT NULL,
  read_at INTEGER
);
CREATE INDEX IF NOT EXISTS idx_messages_conv ON messages (conv_id, created_at);
CREATE TABLE IF NOT EXISTS otp_codes (
  phone TEXT NOT NULL,
  role TEXT NOT NULL,
  code_hash TEXT NOT NULL,
  expires_at INTEGER NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0,
  created_at INTEGER NOT NULL,
  PRIMARY KEY (phone, role)
);
CREATE TABLE IF NOT EXISTS login_nonces (
  nonce TEXT PRIMARY KEY,
  role TEXT NOT NULL,
  name TEXT,
  specialty TEXT,
  phone TEXT,
  tg_chat_id TEXT,
  expires_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS push_subs (
  endpoint TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id),
  keys TEXT NOT NULL,
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
  id TEXT PRIMARY KEY,
  booking_id TEXT NOT NULL REFERENCES messages(id),
  client_id TEXT NOT NULL,
  master_id TEXT NOT NULL,
  amount INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'created',
  provider TEXT,
  paid_at INTEGER,
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS payme_txns (
  id TEXT PRIMARY KEY,
  order_id TEXT NOT NULL REFERENCES orders(id),
  amount INTEGER NOT NULL,
  state INTEGER NOT NULL,
  payme_time INTEGER,
  create_time INTEGER NOT NULL,
  perform_time INTEGER,
  cancel_time INTEGER,
  reason INTEGER
);
CREATE TABLE IF NOT EXISTS click_txns (
  prepare_id INTEGER PRIMARY KEY AUTOINCREMENT,
  click_trans_id TEXT UNIQUE NOT NULL,
  order_id TEXT NOT NULL REFERENCES orders(id),
  amount INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'prepared',
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS portfolio (
  id TEXT PRIMARY KEY,
  master_id TEXT NOT NULL REFERENCES users(id),
  category TEXT NOT NULL,
  style TEXT NOT NULL,
  image TEXT NOT NULL,
  caption TEXT NOT NULL DEFAULT '',
  created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_portfolio_style ON portfolio (category, style, created_at);
CREATE TABLE IF NOT EXISTS care_videos (
  id TEXT PRIMARY KEY,
  topic TEXT NOT NULL,
  youtube_id TEXT NOT NULL,
  title TEXT NOT NULL,
  channel TEXT,
  views INTEGER,
  likes INTEGER,
  comments INTEGER,
  published_at TEXT,
  source TEXT NOT NULL DEFAULT 'manual',
  pinned INTEGER DEFAULT 0,
  added_at INTEGER NOT NULL,
  UNIQUE (topic, youtube_id)
);
"""

# Demo ustalar — sinab ko'rish uchun (telefon raqami bilan "usta" sifatida kirsangiz, shu profilga tushasiz)
DEMO_MASTERS = [
    dict(name="Dilnoza Karimova", phone="+998900000001", specialty="Kolorist · balayage, airtouch",
         bio="12 yillik tajriba. Murakkab blond va rang tuzatish.", rating=4.9),
    dict(name="Madina Yusupova", phone="+998900000002", specialty="Brow-master · pudra, mikroblading",
         bio="Qosh arxitekturasi va laminatsiya.", rating=4.8),
    dict(name="Sevara Aliyeva", phone="+998900000003", specialty="Nail-art · shellac, xina",
         bio="Kelinlar uchun tirnoq va mehendi dizayni.", rating=5.0),
]

USER_COLS = "id, role, name, phone, specialty, bio, rating, is_demo"


def _parse_msg(r):
    if not r:
        return None
    r = dict(r)
    r["meta"] = json.loads(r["meta"]) if r.get("meta") else None
    return r


def _public_user(u):
    if not u:
        return None
    return {k: u[k] for k in ("id", "role", "name", "specialty", "bio", "rating")}


class Database:
    def __init__(self, path):
        self.lock = threading.RLock()
        self.conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.conn.row_factory = lambda c, row: {d[0]: row[i] for i, d in enumerate(c.description)}
        self.conn.executescript(SCHEMA)
        cols = [c["name"] for c in self.all("PRAGMA table_info(users)")]
        if "tg_chat_id" not in cols:
            self.run("ALTER TABLE users ADD COLUMN tg_chat_id TEXT")
        if "consent_at" not in cols:
            self.run("ALTER TABLE users ADD COLUMN consent_at INTEGER")
        if "lang" not in cols:
            self.run("ALTER TABLE users ADD COLUMN lang TEXT DEFAULT 'uz'")
        # Demo ustalarni bir marta yaratamiz (productionda SEED_DEMO=0 bilan o'chiriladi)
        if os.environ.get("SEED_DEMO") != "0":
            for m in DEMO_MASTERS:
                if not self.one("SELECT id FROM users WHERE phone = ? AND role = 'master'", m["phone"]):
                    self._insert_user(str(uuid.uuid4()), "master", m["name"], m["phone"], m["specialty"], m["bio"], m["rating"], 1)

    # ---------------------------------------------------------------- past daraja
    def run(self, sql, *a):
        with self.lock:
            return self.conn.execute(sql, a)

    def one(self, sql, *a):
        with self.lock:
            return self.conn.execute(sql, a).fetchone()

    def all(self, sql, *a):
        with self.lock:
            return self.conn.execute(sql, a).fetchall()

    def close(self):
        with self.lock:
            self.conn.close()

    def _insert_user(self, id_, role, name, phone, specialty, bio, rating, is_demo):
        self.run("INSERT INTO users (id, role, name, phone, specialty, bio, rating, is_demo, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
                 id_, role, name, phone, specialty, bio, rating, is_demo, now_ms())

    def _user_row(self, id_):
        return self.one(f"SELECT {USER_COLS} FROM users WHERE id = ?", id_)

    # ---------------------------------------------------------------- foydalanuvchilar
    def user(self, id_):
        return _public_user(self._user_row(str(id_ or "")))

    def user_by_token(self, t):
        # Sessiya 30 kun amal qiladi
        return self.one(
            "SELECT u.id, u.role, u.name, u.phone, u.specialty, u.bio, u.rating, u.lang FROM sessions s "
            "JOIN users u ON u.id = s.user_id WHERE s.token = ? AND s.created_at > ?",
            hash_token(t), now_ms() - 30 * 86400000)

    def master_exists(self, phone):
        return bool(self.one("SELECT id FROM users WHERE phone = ? AND role = 'master'", phone))

    def upsert_user(self, role, phone, name, specialty):
        with self.lock:
            found = self.one("SELECT id FROM users WHERE phone = ? AND role = ?", phone, role)
            if found:
                self.run("UPDATE users SET name = COALESCE(NULLIF(?, ''), name), specialty = COALESCE(NULLIF(?, ''), specialty) WHERE id = ?",
                         name or "", specialty or "", found["id"])
                return self._user_row(found["id"])
            id_ = str(uuid.uuid4())
            self._insert_user(id_, role, name or ("Usta" if role == "master" else "Mijoz"), phone, specialty or None, None, None, 0)
            return self._user_row(id_)

    def create_session(self, token, user_id):
        self.run("INSERT INTO sessions (token, user_id, created_at) VALUES (?,?,?)", hash_token(token), user_id, now_ms())

    def set_lang(self, user_id, lang):
        self.run("UPDATE users SET lang = ? WHERE id = ?", "ru" if lang == "ru" else "uz", user_id)

    def lang_of(self, user_id):
        r = self.one("SELECT lang FROM users WHERE id = ?", user_id)
        return (r and r["lang"]) or "uz"

    def set_consent(self, user_id):
        self.run("UPDATE users SET consent_at = COALESCE(consent_at, ?) WHERE id = ?", now_ms(), user_id)

    def set_telegram(self, user_id, chat_id):
        self.run("UPDATE users SET tg_chat_id = ? WHERE id = ?", str(chat_id), user_id)

    def telegram_of(self, user_id):
        r = self.one("SELECT tg_chat_id FROM users WHERE id = ?", user_id)
        return r["tg_chat_id"] if r else None

    def masters(self):
        return self.all("SELECT id, name, specialty, bio, rating, is_demo FROM users WHERE role = 'master' ORDER BY rating DESC, name")

    # ---------------------------------------------------------------- band qilish
    def booking_conflict(self, master_id, date, tm, duration, exclude_id=None):
        """Ustaning shu kundagi tasdiqlangan yozilishlari bilan vaqt kesishadimi."""
        start = to_min(tm)
        end = start + max(15, _num(duration))
        rows = self.all(
            "SELECT m.id, m.meta FROM messages m JOIN conversations c ON c.id = m.conv_id "
            "WHERE c.master_id = ? AND m.kind = 'booking' AND json_extract(m.meta, '$.status') = 'accepted' "
            "AND json_extract(m.meta, '$.date') = ?", master_id, date)
        for r in rows:
            if r["id"] == exclude_id:
                continue
            b = json.loads(r["meta"])
            s2 = to_min(b.get("time"))
            e2 = s2 + max(15, _num(b.get("duration")))
            if start < e2 and s2 < end:
                return True
        return False

    def day_bookings(self, master_id, date):
        """Ustaning shu kundagi tasdiqlangan yozilishlari: [{id, time, duration}]."""
        return self.all(
            "SELECT m.id, json_extract(m.meta, '$.time') AS time, json_extract(m.meta, '$.duration') AS duration "
            "FROM messages m JOIN conversations c ON c.id = m.conv_id "
            "WHERE c.master_id = ? AND m.kind = 'booking' AND json_extract(m.meta, '$.status') = 'accepted' "
            "AND json_extract(m.meta, '$.date') = ?", master_id, date)

    def schedule_range(self, frm, to):
        rows = self.all(
            "SELECT m.id, m.meta, c.master_id, c.client_id, cl.name AS client_name "
            "FROM messages m JOIN conversations c ON c.id = m.conv_id JOIN users cl ON cl.id = c.client_id "
            "WHERE m.kind = 'booking' AND json_extract(m.meta, '$.status') = 'accepted' "
            "AND json_extract(m.meta, '$.date') BETWEEN ? AND ? "
            "ORDER BY json_extract(m.meta, '$.date'), json_extract(m.meta, '$.time')", frm, to)
        return [{**r, "meta": json.loads(r["meta"])} for r in rows]

    # ---------------------------------------------------------------- portfolio (usta ishlari)
    _PF = ("SELECT p.*, u.name AS master_name, u.specialty AS master_specialty, u.rating AS master_rating "
           "FROM portfolio p JOIN users u ON u.id = p.master_id ")

    def portfolio_add(self, master_id, category, style, image, caption):
        id_ = str(uuid.uuid4())
        self.run("INSERT INTO portfolio (id, master_id, category, style, image, caption, created_at) VALUES (?,?,?,?,?,?,?)",
                 id_, master_id, category, style, image, caption, now_ms())
        return self.portfolio_get(id_)

    def portfolio_get(self, id_):
        return self.one(self._PF + "WHERE p.id = ?", str(id_ or ""))

    def portfolio_list(self, category=None, style=None, master_id=None, limit=30):
        return self.all(self._PF + "WHERE (? IS NULL OR p.category = ?) AND (? IS NULL OR p.style = ?) "
                        "AND (? IS NULL OR p.master_id = ?) ORDER BY p.created_at DESC LIMIT ?",
                        category, category, style, style, master_id, master_id, limit)

    def portfolio_count(self, master_id):
        return self.one("SELECT COUNT(*) AS n FROM portfolio WHERE master_id = ?", master_id)["n"]

    def upload_in_use(self, url):
        """Rasm boshqa joyda (suhbat yoki portfolio) ishlatilganmi."""
        return bool(self.one("SELECT 1 AS x FROM messages WHERE meta LIKE ? LIMIT 1", f"%{url}%")
                    or self.one("SELECT 1 AS x FROM portfolio WHERE image = ? LIMIT 1", url))

    def portfolio_delete(self, id_):
        self.run("DELETE FROM portfolio WHERE id = ?", id_)

    def upcoming_bookings(self, user_id, from_date):
        rows = self.all(
            "SELECT m.id, m.conv_id, m.meta, m.created_at, "
            "CASE WHEN c.client_id = ? THEN ms.name ELSE cl.name END AS other_name "
            "FROM messages m JOIN conversations c ON c.id = m.conv_id "
            "JOIN users cl ON cl.id = c.client_id JOIN users ms ON ms.id = c.master_id "
            "WHERE m.kind = 'booking' AND (c.client_id = ? OR c.master_id = ?) "
            "AND json_extract(m.meta, '$.status') IN ('pending', 'accepted') "
            "AND json_extract(m.meta, '$.date') >= ? "
            "ORDER BY json_extract(m.meta, '$.date'), json_extract(m.meta, '$.time') LIMIT 50",
            user_id, user_id, user_id, from_date)
        return [{**r, "meta": json.loads(r["meta"])} for r in rows]

    # ---------------------------------------------------------------- suhbatlar
    def conversation(self, id_):
        return self.one("SELECT * FROM conversations WHERE id = ?", str(id_ or ""))

    def open_conversation(self, client_id, master_id):
        with self.lock:
            c = self.one("SELECT * FROM conversations WHERE client_id = ? AND master_id = ?", client_id, master_id)
            if not c:
                id_ = str(uuid.uuid4())
                self.run("INSERT INTO conversations (id, client_id, master_id, created_at) VALUES (?,?,?,?)", id_, client_id, master_id, now_ms())
                c = self.conversation(id_)
            return c

    def conversations_for(self, me):
        rows = self.all("""
          SELECT c.id, c.client_id, c.master_id, c.created_at,
            (SELECT json_object('kind', m.kind, 'body', m.body, 'sender_id', m.sender_id, 'created_at', m.created_at)
               FROM messages m WHERE m.conv_id = c.id ORDER BY m.created_at DESC LIMIT 1) AS last,
            (SELECT COUNT(*) FROM messages m WHERE m.conv_id = c.id AND m.sender_id != ? AND m.read_at IS NULL) AS unread,
            COALESCE((SELECT MAX(created_at) FROM messages m WHERE m.conv_id = c.id), c.created_at) AS activity
          FROM conversations c WHERE c.client_id = ? OR c.master_id = ?
          ORDER BY activity DESC""", me["id"], me["id"], me["id"])
        out = []
        for c in rows:
            other_id = c["master_id"] if c["client_id"] == me["id"] else c["client_id"]
            out.append({
                "id": c["id"],
                "other": _public_user(self._user_row(other_id)),
                "last": json.loads(c["last"]) if c["last"] else None,
                "unread": c["unread"],
                "activity": c["activity"],
            })
        return out

    def contacts_of(self, id_):
        rows = self.all("SELECT master_id AS id FROM conversations WHERE client_id = ? UNION SELECT client_id FROM conversations WHERE master_id = ?", id_, id_)
        return [r["id"] for r in rows]

    def add_message(self, conv_id, sender_id, kind, body, meta, client_id):
        id_ = str(uuid.uuid4())
        self.run("INSERT INTO messages (id, conv_id, sender_id, kind, body, meta, client_id, created_at) VALUES (?,?,?,?,?,?,?,?)",
                 id_, conv_id, sender_id, kind, body, json.dumps(meta, ensure_ascii=False) if meta is not None else None,
                 client_id or None, now_ms())
        return self.message(id_)

    def message(self, id_):
        if not isinstance(id_, (str, int)):
            return None
        return _parse_msg(self.one("SELECT * FROM messages WHERE id = ?", str(id_)))

    def messages(self, conv_id, before, limit):
        rows = self.all("SELECT * FROM messages WHERE conv_id = ? AND created_at < ? ORDER BY created_at DESC LIMIT ?",
                        conv_id, before if before is not None else 2 ** 53, limit)
        return [_parse_msg(r) for r in reversed(rows)]

    def mark_read(self, conv_id, reader_id):
        at = now_ms()
        cur = self.run("UPDATE messages SET read_at = ? WHERE conv_id = ? AND sender_id != ? AND read_at IS NULL", at, conv_id, reader_id)
        return at if cur.rowcount else None

    def update_meta(self, id_, meta):
        self.run("UPDATE messages SET meta = ? WHERE id = ?", json.dumps(meta, ensure_ascii=False), id_)
        return self.message(id_)

    # ---------------------------------------------------------------- OTP (SMS kod)
    def otp_save(self, phone, role, code_hash, ttl_ms):
        t = now_ms()
        self.run("""INSERT INTO otp_codes (phone, role, code_hash, expires_at, attempts, created_at) VALUES (?,?,?,?,0,?)
          ON CONFLICT (phone, role) DO UPDATE SET code_hash = excluded.code_hash, expires_at = excluded.expires_at,
          attempts = 0, created_at = excluded.created_at""", phone, role, code_hash, t + ttl_ms, t)

    def otp_get(self, phone, role):
        return self.one("SELECT * FROM otp_codes WHERE phone = ? AND role = ?", phone, role)

    def otp_attempt(self, phone, role):
        self.run("UPDATE otp_codes SET attempts = attempts + 1 WHERE phone = ? AND role = ?", phone, role)

    def otp_delete(self, phone, role):
        self.run("DELETE FROM otp_codes WHERE phone = ? AND role = ?", phone, role)

    # ---------------------------------------------------------------- Telegram orqali kirish
    def nonce_create(self, nonce, role, name, specialty, ttl_ms):
        self.run("DELETE FROM login_nonces WHERE expires_at < ?", now_ms())
        self.run("INSERT INTO login_nonces (nonce, role, name, specialty, expires_at) VALUES (?,?,?,?,?)",
                 nonce, role, name, specialty or None, now_ms() + ttl_ms)

    def nonce_get(self, nonce):
        return self.one("SELECT * FROM login_nonces WHERE nonce = ? AND expires_at > ?", nonce, now_ms())

    def nonce_bind_chat(self, nonce, chat_id):
        self.run("UPDATE login_nonces SET tg_chat_id = ? WHERE nonce = ? AND expires_at > ?", str(chat_id), nonce, now_ms())

    def nonce_by_chat(self, chat_id):
        return self.one("SELECT * FROM login_nonces WHERE tg_chat_id = ? AND expires_at > ? ORDER BY expires_at DESC LIMIT 1",
                        str(chat_id), now_ms())

    def nonce_verify(self, nonce, phone):
        self.run("UPDATE login_nonces SET phone = ? WHERE nonce = ?", phone, nonce)

    def nonce_delete(self, nonce):
        self.run("DELETE FROM login_nonces WHERE nonce = ?", nonce)

    # ---------------------------------------------------------------- Web Push
    def push_save(self, user_id, sub):
        self.run("""INSERT INTO push_subs (endpoint, user_id, keys, created_at) VALUES (?,?,?,?)
          ON CONFLICT (endpoint) DO UPDATE SET user_id = excluded.user_id, keys = excluded.keys""",
                 sub["endpoint"], user_id, json.dumps(sub["keys"]), now_ms())

    def push_subs(self, user_id):
        return [{"endpoint": r["endpoint"], "keys": json.loads(r["keys"])}
                for r in self.all("SELECT endpoint, keys FROM push_subs WHERE user_id = ?", user_id)]

    def push_delete(self, endpoint):
        self.run("DELETE FROM push_subs WHERE endpoint = ?", endpoint)

    # ---------------------------------------------------------------- buyurtmalar (oldindan to'lov)
    def order_for_booking(self, booking_id):
        return self.one("SELECT * FROM orders WHERE booking_id = ? AND status IN ('created','paid') ORDER BY created_at DESC LIMIT 1", booking_id)

    def create_order(self, booking_id, client_id, master_id, amount):
        with self.lock:
            # qisqa raqamli ID — Payme/Click uchun qulay
            while True:
                id_ = str(now_ms())[-8:] + str(random.randint(10, 99))
                if not self.order(id_):
                    break
            self.run("INSERT INTO orders (id, booking_id, client_id, master_id, amount, created_at) VALUES (?,?,?,?,?,?)",
                     id_, booking_id, client_id, master_id, int(amount), now_ms())
            return self.order(id_)

    def order(self, id_):
        return self.one("SELECT * FROM orders WHERE id = ?", str(id_))

    def mark_order_paid(self, id_, provider):
        with self.lock:
            cur = self.run("UPDATE orders SET status = 'paid', provider = ?, paid_at = ? WHERE id = ? AND status = 'created'", provider, now_ms(), id_)
            return self.order(id_) if cur.rowcount else None

    def cancel_order(self, id_, refunded):
        self.run("UPDATE orders SET status = ? WHERE id = ?", "refunded" if refunded else "cancelled", id_)

    def payme_txn(self, id_):
        return self.one("SELECT * FROM payme_txns WHERE id = ?", id_)

    def payme_active_for_order(self, order_id):
        return self.one("SELECT 1 FROM payme_txns WHERE order_id = ? AND state = 1", order_id)

    def payme_create(self, id_, order_id, amount, payme_time):
        self.run("INSERT INTO payme_txns (id, order_id, amount, state, payme_time, create_time) VALUES (?,?,?,1,?,?)",
                 id_, order_id, amount, payme_time, now_ms())
        return self.payme_txn(id_)

    PAYME_FIELDS = {"state", "perform_time", "cancel_time", "reason"}

    def payme_update(self, id_, fields):
        keys = [k for k in fields if k in self.PAYME_FIELDS]
        sets = ", ".join(f"{k} = ?" for k in keys)
        self.run(f"UPDATE payme_txns SET {sets} WHERE id = ?", *[fields[k] for k in keys], id_)
        return self.payme_txn(id_)

    def payme_statement(self, frm, to):
        return self.all("SELECT * FROM payme_txns WHERE payme_time BETWEEN ? AND ? ORDER BY payme_time", frm, to)

    def click_prepare(self, click_trans_id, order_id, amount):
        self.run("INSERT INTO click_txns (click_trans_id, order_id, amount, created_at) VALUES (?,?,?,?) ON CONFLICT (click_trans_id) DO NOTHING",
                 click_trans_id, order_id, amount, now_ms())
        return self.click_txn(click_trans_id)

    def click_txn(self, id_):
        return self.one("SELECT * FROM click_txns WHERE click_trans_id = ?", id_)

    def click_update(self, id_, status):
        self.run("UPDATE click_txns SET status = ? WHERE click_trans_id = ?", status, id_)

    # ---------------------------------------------------------------- tozalash
    def cleanup(self):
        t = now_ms()
        self.run("DELETE FROM sessions WHERE created_at < ?", t - 30 * 86400000)
        self.run("DELETE FROM otp_codes WHERE expires_at < ?", t)
        self.run("DELETE FROM login_nonces WHERE expires_at < ?", t)

    # ---------------------------------------------------------------- admin
    def ensure_admin(self):
        with self.lock:
            f = self.one("SELECT id FROM users WHERE phone = 'admin' AND role = 'admin'")
            if f:
                return self._user_row(f["id"])
            id_ = str(uuid.uuid4())
            self._insert_user(id_, "admin", "Administrator", "admin", None, None, None, 0)
            return self._user_row(id_)

    def stats(self):
        n = lambda sql, *a: self.one(sql, *a)["n"]  # noqa: E731
        day_ago = now_ms() - 86400000
        bookings = self.all("SELECT json_extract(meta, '$.status') AS st, COUNT(*) n, COALESCE(SUM(json_extract(meta,'$.price')),0) sum "
                            "FROM messages WHERE kind = 'booking' GROUP BY st")
        daily = self.all("SELECT strftime('%Y-%m-%d', created_at / 1000, 'unixepoch', 'localtime') d, COUNT(*) n "
                         "FROM messages WHERE created_at > ? GROUP BY d ORDER BY d", now_ms() - 14 * 86400000)
        return {
            "clients": n("SELECT COUNT(*) n FROM users WHERE role = 'client'"),
            "masters": n("SELECT COUNT(*) n FROM users WHERE role = 'master'"),
            "conversations": n("SELECT COUNT(*) n FROM conversations"),
            "messages": n("SELECT COUNT(*) n FROM messages"),
            "messages24h": n("SELECT COUNT(*) n FROM messages WHERE created_at > ?", day_ago),
            "looks": n("SELECT COUNT(*) n FROM messages WHERE kind = 'look'"),
            "bookings": {b["st"]: {"count": b["n"], "sum": b["sum"]} for b in bookings},
            "daily": daily,
        }

    def users(self, role):
        return self.all("""SELECT u.id, u.role, u.name, u.phone, u.specialty, u.rating, u.is_demo, u.created_at,
            (SELECT COUNT(*) FROM conversations c WHERE c.client_id = u.id OR c.master_id = u.id) AS convs
          FROM users u WHERE u.role = ? ORDER BY u.created_at DESC""", role)

    def create_master(self, name, phone, specialty, bio):
        with self.lock:
            if self.master_exists(phone):
                raise HttpError(409, "Bu raqamli usta allaqachon bor")
            id_ = str(uuid.uuid4())
            self._insert_user(id_, "master", name, phone, specialty or None, bio or None, None, 0)
            return self._user_row(id_)

    def update_master(self, id_, name=None, specialty=None, bio=None, rating=None):
        self.run("""UPDATE users SET name = COALESCE(?, name), specialty = COALESCE(?, specialty), bio = COALESCE(?, bio),
          rating = COALESCE(?, rating) WHERE id = ? AND role = 'master'""", name, specialty, bio, rating, id_)
        return self._user_row(id_)

    def delete_user(self, id_):
        """Foydalanuvchi va unga tegishli barcha ma'lumotlar (shaxsiy ma'lumotlarni o'chirish huquqi).
        Qaytaradi: diskdan o'chirilishi kerak bo'lgan yuklangan rasmlar ro'yxati."""
        with self.lock:
            rows = self.all("""SELECT json_extract(meta, '$.url') AS a, json_extract(meta, '$.image') AS b FROM messages
              WHERE kind IN ('image', 'look') AND conv_id IN (SELECT id FROM conversations WHERE client_id = ? OR master_id = ?)""", id_, id_)
            files = [x for r in rows for x in (r["a"], r["b"]) if x]
            files += [r["image"] for r in self.all("SELECT image FROM portfolio WHERE master_id = ?", id_)]
            convs = "SELECT id FROM conversations WHERE client_id = ? OR master_id = ?"
            orders = f"SELECT id FROM orders WHERE booking_id IN (SELECT id FROM messages WHERE conv_id IN ({convs}))"
            self.conn.execute("BEGIN")
            try:
                self.conn.execute(f"DELETE FROM payme_txns WHERE order_id IN ({orders})", (id_, id_))
                self.conn.execute(f"DELETE FROM click_txns WHERE order_id IN ({orders})", (id_, id_))
                self.conn.execute(f"DELETE FROM orders WHERE booking_id IN (SELECT id FROM messages WHERE conv_id IN ({convs}))", (id_, id_))
                self.conn.execute(f"DELETE FROM messages WHERE conv_id IN ({convs})", (id_, id_))
                self.conn.execute("DELETE FROM push_subs WHERE user_id = ?", (id_,))
                self.conn.execute("DELETE FROM portfolio WHERE master_id = ?", (id_,))
                self.conn.execute("DELETE FROM conversations WHERE client_id = ? OR master_id = ?", (id_, id_))
                self.conn.execute("DELETE FROM sessions WHERE user_id = ?", (id_,))
                self.conn.execute("DELETE FROM users WHERE id = ? AND role != 'admin'", (id_,))
                self.conn.execute("COMMIT")
            except Exception:
                self.conn.execute("ROLLBACK")
                raise
            return files

    def bookings(self):
        rows = self.all("""SELECT m.id, m.meta, m.created_at, cl.name AS client, ms.name AS master
          FROM messages m JOIN conversations c ON c.id = m.conv_id
          JOIN users cl ON cl.id = c.client_id JOIN users ms ON ms.id = c.master_id
          WHERE m.kind = 'booking' ORDER BY m.created_at DESC LIMIT 200""")
        return [{**r, "meta": json.loads(r["meta"])} for r in rows]

    # ---------------------------------------------------------------- parvarish videolari
    def care_videos(self):
        return self.all("SELECT * FROM care_videos ORDER BY topic, pinned DESC, added_at DESC")

    def care_upsert(self, v):
        self.run("""INSERT INTO care_videos (id, topic, youtube_id, title, channel, views, likes, comments, published_at, source, added_at)
          VALUES (?,?,?,?,?,?,?,?,?,?,?)
          ON CONFLICT (topic, youtube_id) DO UPDATE SET title = excluded.title, channel = excluded.channel,
            views = excluded.views, likes = excluded.likes, comments = excluded.comments, published_at = excluded.published_at""",
                 str(uuid.uuid4()), v["topic"], v["youtube_id"], v["title"], v.get("channel"), v.get("views"), v.get("likes"),
                 v.get("comments"), v.get("published_at"), v.get("source") or "manual", now_ms())

    def care_delete(self, id_):
        self.run("DELETE FROM care_videos WHERE id = ?", id_)

    def care_pin(self, id_, pinned):
        self.run("UPDATE care_videos SET pinned = ? WHERE id = ?", 1 if pinned else 0, id_)

    def care_clear_api(self, topic):
        self.run("DELETE FROM care_videos WHERE topic = ? AND source = 'api' AND pinned = 0", topic)


class HttpError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message
