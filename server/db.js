// SQLite qatlami (node:sqlite — Node 22.5+). Barcha so'rovlar parametrli (SQL-injection'dan himoya).
import { DatabaseSync } from 'node:sqlite';
import { randomUUID, createHash } from 'node:crypto';

// Sessiya tokenlari bazada xesh ko'rinishida saqlanadi: baza sizib chiqsa ham, ular bilan kirib bo'lmaydi
const hashToken = (t) => createHash('sha256').update(String(t)).digest('hex');
const toMin = (hhmm) => { const [h, m] = String(hhmm).split(':').map(Number); return h * 60 + m; };

const SCHEMA = `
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
`;

// Demo ustalar — sinab ko'rish uchun (telefon raqami bilan "usta" sifatida kirsangiz, shu profilga tushasiz)
const DEMO_MASTERS = [
  { name: 'Dilnoza Karimova', phone: '+998900000001', specialty: 'Kolorist · balayage, airtouch', bio: '12 yillik tajriba. Murakkab blond va rang tuzatish.', rating: 4.9 },
  { name: 'Madina Yusupova', phone: '+998900000002', specialty: 'Brow-master · pudra, mikroblading', bio: 'Qosh arxitekturasi va laminatsiya.', rating: 4.8 },
  { name: 'Sevara Aliyeva', phone: '+998900000003', specialty: 'Nail-art · shellac, xina', bio: 'Kelinlar uchun tirnoq va mehendi dizayni.', rating: 5.0 },
];

const parseMsg = (r) => r && { ...r, meta: r.meta ? JSON.parse(r.meta) : null };

export function openDb(file) {
  const db = new DatabaseSync(file);
  db.exec(SCHEMA);
  // Migratsiya: eski bazalarga yangi ustun
  const cols = db.prepare('PRAGMA table_info(users)').all().map((c) => c.name);
  if (!cols.includes('tg_chat_id')) db.exec('ALTER TABLE users ADD COLUMN tg_chat_id TEXT');
  if (!cols.includes('consent_at')) db.exec('ALTER TABLE users ADD COLUMN consent_at INTEGER');
  if (!cols.includes('lang')) db.exec("ALTER TABLE users ADD COLUMN lang TEXT DEFAULT 'uz'");

  const q = (sql) => db.prepare(sql);
  const now = () => Date.now();

  const s = {
    userById: q('SELECT id, role, name, phone, specialty, bio, rating, is_demo FROM users WHERE id = ?'),
    userByPhone: q('SELECT id FROM users WHERE phone = ? AND role = ?'),
    insertUser: q('INSERT INTO users (id, role, name, phone, specialty, bio, rating, is_demo, created_at) VALUES (?,?,?,?,?,?,?,?,?)'),
    updateUser: q('UPDATE users SET name = COALESCE(NULLIF(?, \'\'), name), specialty = COALESCE(NULLIF(?, \'\'), specialty) WHERE id = ?'),
    session: q('INSERT INTO sessions (token, user_id, created_at) VALUES (?,?,?)'),
    byToken: q('SELECT u.id, u.role, u.name, u.phone, u.specialty, u.bio, u.rating, u.lang FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ? AND s.created_at > ?'),
    masters: q('SELECT id, name, specialty, bio, rating, is_demo FROM users WHERE role = \'master\' ORDER BY rating DESC, name'),
    conv: q('SELECT * FROM conversations WHERE id = ?'),
    convPair: q('SELECT * FROM conversations WHERE client_id = ? AND master_id = ?'),
    insertConv: q('INSERT INTO conversations (id, client_id, master_id, created_at) VALUES (?,?,?,?)'),
    convsFor: q(`
      SELECT c.id, c.client_id, c.master_id, c.created_at,
        (SELECT json_object('kind', m.kind, 'body', m.body, 'sender_id', m.sender_id, 'created_at', m.created_at)
           FROM messages m WHERE m.conv_id = c.id ORDER BY m.created_at DESC LIMIT 1) AS last,
        (SELECT COUNT(*) FROM messages m WHERE m.conv_id = c.id AND m.sender_id != ? AND m.read_at IS NULL) AS unread,
        COALESCE((SELECT MAX(created_at) FROM messages m WHERE m.conv_id = c.id), c.created_at) AS activity
      FROM conversations c WHERE c.client_id = ? OR c.master_id = ?
      ORDER BY activity DESC`),
    contacts: q('SELECT master_id AS id FROM conversations WHERE client_id = ? UNION SELECT client_id FROM conversations WHERE master_id = ?'),
    insertMsg: q('INSERT INTO messages (id, conv_id, sender_id, kind, body, meta, client_id, created_at) VALUES (?,?,?,?,?,?,?,?)'),
    msg: q('SELECT * FROM messages WHERE id = ?'),
    msgs: q('SELECT * FROM messages WHERE conv_id = ? AND created_at < ? ORDER BY created_at DESC LIMIT ?'),
    markRead: q('UPDATE messages SET read_at = ? WHERE conv_id = ? AND sender_id != ? AND read_at IS NULL'),
    updateMeta: q('UPDATE messages SET meta = ? WHERE id = ?'),
    careAll: q('SELECT * FROM care_videos ORDER BY topic, pinned DESC, added_at DESC'),
    careUpsert: q(`INSERT INTO care_videos (id, topic, youtube_id, title, channel, views, likes, comments, published_at, source, added_at)
      VALUES (?,?,?,?,?,?,?,?,?,?,?)
      ON CONFLICT (topic, youtube_id) DO UPDATE SET title = excluded.title, channel = excluded.channel,
        views = excluded.views, likes = excluded.likes, comments = excluded.comments, published_at = excluded.published_at`),
    careDelete: q('DELETE FROM care_videos WHERE id = ?'),
    carePin: q('UPDATE care_videos SET pinned = ? WHERE id = ?'),
    careClearApi: q("DELETE FROM care_videos WHERE topic = ? AND source = 'api' AND pinned = 0"),
  };

  // Demo ustalarni bir marta yaratamiz (productionda SEED_DEMO=0 bilan o'chiriladi)
  for (const m of process.env.SEED_DEMO === '0' ? [] : DEMO_MASTERS) {
    if (!s.userByPhone.get(m.phone, 'master')) {
      s.insertUser.run(randomUUID(), 'master', m.name, m.phone, m.specialty, m.bio, m.rating, 1, now());
    }
  }

  const publicUser = (u) => u && { id: u.id, role: u.role, name: u.name, specialty: u.specialty, bio: u.bio, rating: u.rating };

  return {
    user: (id) => publicUser(s.userById.get(id)),
    // Sessiya 30 kun amal qiladi
    userByToken: (t) => s.byToken.get(hashToken(t), now() - 30 * 86400000) ?? null,
    masterExists: (phone) => Boolean(s.userByPhone.get(phone, 'master')),
    upsertUser({ role, phone, name, specialty }) {
      const found = s.userByPhone.get(phone, role);
      if (found) {
        s.updateUser.run(name ?? '', specialty ?? '', found.id);
        return s.userById.get(found.id);
      }
      const id = randomUUID();
      s.insertUser.run(id, role, name || (role === 'master' ? 'Usta' : 'Mijoz'), phone, specialty || null, null, null, 0, now());
      return s.userById.get(id);
    },
    createSession: (token, userId) => s.session.run(hashToken(token), userId, now()),
    /** Ustaning shu kundagi tasdiqlangan yozilishlari bilan vaqt kesishadimi */
    bookingConflict(masterId, date, time, duration, excludeId = null) {
      const start = toMin(time), end = start + Math.max(15, Number(duration) || 60);
      const rows = db.prepare(`SELECT m.id, m.meta FROM messages m JOIN conversations c ON c.id = m.conv_id
        WHERE c.master_id = ? AND m.kind = 'booking' AND json_extract(m.meta, '$.status') = 'accepted'
          AND json_extract(m.meta, '$.date') = ?`).all(masterId, date);
      return rows.some((r) => {
        if (r.id === excludeId) return false;
        const b = JSON.parse(r.meta);
        const s2 = toMin(b.time), e2 = s2 + Math.max(15, Number(b.duration) || 60);
        return start < e2 && s2 < end;
      });
    },
    masters: () => s.masters.all(),
    /** Ustaning shu kundagi tasdiqlangan yozilishlari: [{ id, time, duration }] */
    dayBookings(masterId, date) {
      return db.prepare(`SELECT m.id, json_extract(m.meta, '$.time') AS time, json_extract(m.meta, '$.duration') AS duration
        FROM messages m JOIN conversations c ON c.id = m.conv_id
        WHERE c.master_id = ? AND m.kind = 'booking' AND json_extract(m.meta, '$.status') = 'accepted'
          AND json_extract(m.meta, '$.date') = ?`).all(masterId, date);
    },
    /** Jadval: [from, to] oralig'idagi barcha tasdiqlangan yozilishlar */
    scheduleRange(from, to) {
      return db.prepare(`SELECT m.id, m.meta, c.master_id, c.client_id, cl.name AS client_name
        FROM messages m JOIN conversations c ON c.id = m.conv_id JOIN users cl ON cl.id = c.client_id
        WHERE m.kind = 'booking' AND json_extract(m.meta, '$.status') = 'accepted'
          AND json_extract(m.meta, '$.date') BETWEEN ? AND ?
        ORDER BY json_extract(m.meta, '$.date'), json_extract(m.meta, '$.time')`).all(from, to)
        .map((r) => ({ ...r, meta: JSON.parse(r.meta) }));
    },
    // ---------------- portfolio (usta ishlari)
    portfolioAdd({ masterId, category, style, image, caption }) {
      const id = randomUUID();
      db.prepare('INSERT INTO portfolio (id, master_id, category, style, image, caption, created_at) VALUES (?,?,?,?,?,?,?)')
        .run(id, masterId, category, style, image, caption, now());
      return this.portfolioGet(id);
    },
    portfolioGet: (id) => db.prepare(`SELECT p.*, u.name AS master_name, u.specialty AS master_specialty, u.rating AS master_rating
      FROM portfolio p JOIN users u ON u.id = p.master_id WHERE p.id = ?`).get(String(id ?? '')) ?? null,
    portfolioList({ category = null, style = null, masterId = null, limit = 30 } = {}) {
      return db.prepare(`SELECT p.*, u.name AS master_name, u.specialty AS master_specialty, u.rating AS master_rating
        FROM portfolio p JOIN users u ON u.id = p.master_id
        WHERE (? IS NULL OR p.category = ?) AND (? IS NULL OR p.style = ?) AND (? IS NULL OR p.master_id = ?)
        ORDER BY p.created_at DESC LIMIT ?`).all(category, category, style, style, masterId, masterId, limit);
    },
    portfolioCount: (masterId) => db.prepare('SELECT COUNT(*) n FROM portfolio WHERE master_id = ?').get(masterId).n,
    // Rasm boshqa joyda (suhbat yoki portfolio) ishlatilganmi
    uploadInUse: (url) => Boolean(db.prepare("SELECT 1 FROM messages WHERE meta LIKE ? LIMIT 1").get(`%${url}%`) || db.prepare('SELECT 1 FROM portfolio WHERE image = ? LIMIT 1').get(url)),
    portfolioDelete: (id) => db.prepare('DELETE FROM portfolio WHERE id = ?').run(id),
    conversation: (id) => s.conv.get(id) ?? null,
    openConversation(clientId, masterId) {
      let c = s.convPair.get(clientId, masterId);
      if (!c) {
        const id = randomUUID();
        s.insertConv.run(id, clientId, masterId, now());
        c = s.conv.get(id);
      }
      return c;
    },
    conversationsFor(me) {
      return s.convsFor.all(me.id, me.id, me.id).map((c) => ({
        id: c.id,
        other: publicUser(s.userById.get(c.client_id === me.id ? c.master_id : c.client_id)),
        last: c.last ? JSON.parse(c.last) : null,
        unread: c.unread,
        activity: c.activity,
      }));
    },
    contactsOf: (id) => s.contacts.all(id, id).map((r) => r.id),
    addMessage({ convId, senderId, kind, body, meta, clientId }) {
      const id = randomUUID();
      s.insertMsg.run(id, convId, senderId, kind, body, meta ? JSON.stringify(meta) : null, clientId || null, now());
      return parseMsg(s.msg.get(id));
    },
    message: (id) => parseMsg(s.msg.get(String(id ?? ''))),
    messages: (convId, before, limit) => s.msgs.all(convId, before ?? Number.MAX_SAFE_INTEGER, limit).reverse().map(parseMsg),
    markRead(convId, readerId) {
      const at = now();
      const r = s.markRead.run(at, convId, readerId);
      return r.changes ? at : null;
    },
    // ---------------- OTP (SMS kod)
    otpSave(phone, role, codeHash, ttlMs) {
      db.prepare(`INSERT INTO otp_codes (phone, role, code_hash, expires_at, attempts, created_at) VALUES (?,?,?,?,0,?)
        ON CONFLICT (phone, role) DO UPDATE SET code_hash = excluded.code_hash, expires_at = excluded.expires_at, attempts = 0, created_at = excluded.created_at`)
        .run(phone, role, codeHash, now() + ttlMs, now());
    },
    otpGet: (phone, role) => db.prepare('SELECT * FROM otp_codes WHERE phone = ? AND role = ?').get(phone, role) ?? null,
    otpAttempt: (phone, role) => db.prepare('UPDATE otp_codes SET attempts = attempts + 1 WHERE phone = ? AND role = ?').run(phone, role),
    otpDelete: (phone, role) => db.prepare('DELETE FROM otp_codes WHERE phone = ? AND role = ?').run(phone, role),

    // ---------------- Telegram orqali kirish
    nonceCreate(nonce, { role, name, specialty }, ttlMs) {
      db.prepare('DELETE FROM login_nonces WHERE expires_at < ?').run(now());
      db.prepare('INSERT INTO login_nonces (nonce, role, name, specialty, expires_at) VALUES (?,?,?,?,?)').run(nonce, role, name, specialty || null, now() + ttlMs);
    },
    nonceGet: (nonce) => db.prepare('SELECT * FROM login_nonces WHERE nonce = ? AND expires_at > ?').get(nonce, now()) ?? null,
    nonceBindChat: (nonce, chatId) => db.prepare('UPDATE login_nonces SET tg_chat_id = ? WHERE nonce = ? AND expires_at > ?').run(String(chatId), nonce, now()),
    nonceByChat: (chatId) => db.prepare('SELECT * FROM login_nonces WHERE tg_chat_id = ? AND expires_at > ? ORDER BY expires_at DESC LIMIT 1').get(String(chatId), now()) ?? null,
    nonceVerify: (nonce, phone) => db.prepare('UPDATE login_nonces SET phone = ? WHERE nonce = ?').run(phone, nonce),
    nonceDelete: (nonce) => db.prepare('DELETE FROM login_nonces WHERE nonce = ?').run(nonce),
    setTelegram: (userId, chatId) => db.prepare('UPDATE users SET tg_chat_id = ? WHERE id = ?').run(String(chatId), userId),
    telegramOf: (userId) => db.prepare('SELECT tg_chat_id FROM users WHERE id = ?').get(userId)?.tg_chat_id ?? null,

    // ---------------- Web Push obunalari
    pushSave(userId, sub) {
      db.prepare(`INSERT INTO push_subs (endpoint, user_id, keys, created_at) VALUES (?,?,?,?)
        ON CONFLICT (endpoint) DO UPDATE SET user_id = excluded.user_id, keys = excluded.keys`).run(sub.endpoint, userId, JSON.stringify(sub.keys), now());
    },
    pushSubs: (userId) => db.prepare('SELECT endpoint, keys FROM push_subs WHERE user_id = ?').all(userId).map((r) => ({ endpoint: r.endpoint, keys: JSON.parse(r.keys) })),
    pushDelete: (endpoint) => db.prepare('DELETE FROM push_subs WHERE endpoint = ?').run(endpoint),

    // ---------------- Buyurtmalar (oldindan to'lov)
    orderForBooking(bookingId) {
      return db.prepare("SELECT * FROM orders WHERE booking_id = ? AND status IN ('created','paid') ORDER BY created_at DESC LIMIT 1").get(bookingId) ?? null;
    },
    createOrder({ bookingId, clientId, masterId, amount }) {
      const id = String(Date.now()).slice(-8) + Math.floor(Math.random() * 90 + 10); // qisqa raqamli ID — Payme/Click uchun qulay
      db.prepare('INSERT INTO orders (id, booking_id, client_id, master_id, amount, created_at) VALUES (?,?,?,?,?,?)').run(id, bookingId, clientId, masterId, amount, now());
      return db.prepare('SELECT * FROM orders WHERE id = ?').get(id);
    },
    order: (id) => db.prepare('SELECT * FROM orders WHERE id = ?').get(id) ?? null,
    markOrderPaid(id, provider) {
      const r = db.prepare("UPDATE orders SET status = 'paid', provider = ?, paid_at = ? WHERE id = ? AND status = 'created'").run(provider, now(), id);
      return r.changes ? db.prepare('SELECT * FROM orders WHERE id = ?').get(id) : null;
    },
    cancelOrder(id, refunded) {
      db.prepare('UPDATE orders SET status = ? WHERE id = ?').run(refunded ? 'refunded' : 'cancelled', id);
    },
    paymeTxn: (id) => db.prepare('SELECT * FROM payme_txns WHERE id = ?').get(id) ?? null,
    paymeActiveForOrder: (orderId) => db.prepare('SELECT 1 FROM payme_txns WHERE order_id = ? AND state = 1').get(orderId) ?? null,
    paymeCreate({ id, order_id, amount, payme_time }) {
      db.prepare('INSERT INTO payme_txns (id, order_id, amount, state, payme_time, create_time) VALUES (?,?,?,1,?,?)').run(id, order_id, amount, payme_time, now());
      return db.prepare('SELECT * FROM payme_txns WHERE id = ?').get(id);
    },
    paymeUpdate(id, f) {
      const sets = Object.keys(f).map((k) => `${k} = ?`).join(', ');
      db.prepare(`UPDATE payme_txns SET ${sets} WHERE id = ?`).run(...Object.values(f), id);
      return db.prepare('SELECT * FROM payme_txns WHERE id = ?').get(id);
    },
    paymeStatement: (from, to) => db.prepare('SELECT * FROM payme_txns WHERE payme_time BETWEEN ? AND ? ORDER BY payme_time').all(from, to),
    clickPrepare({ click_trans_id, order_id, amount }) {
      db.prepare(`INSERT INTO click_txns (click_trans_id, order_id, amount, created_at) VALUES (?,?,?,?)
        ON CONFLICT (click_trans_id) DO NOTHING`).run(click_trans_id, order_id, amount, now());
      return db.prepare('SELECT * FROM click_txns WHERE click_trans_id = ?').get(click_trans_id);
    },
    clickTxn: (id) => db.prepare('SELECT * FROM click_txns WHERE click_trans_id = ?').get(id) ?? null,
    clickUpdate: (id, status) => db.prepare('UPDATE click_txns SET status = ? WHERE click_trans_id = ?').run(status, id),

    setLang: (userId, lang) => db.prepare('UPDATE users SET lang = ? WHERE id = ?').run(lang === 'ru' ? 'ru' : 'uz', userId),
    langOf: (userId) => db.prepare('SELECT lang FROM users WHERE id = ?').get(userId)?.lang ?? 'uz',
    setConsent: (userId) => db.prepare('UPDATE users SET consent_at = COALESCE(consent_at, ?) WHERE id = ?').run(now(), userId),
    // Foydalanuvchining yaqin (bugundan boshlab) band qilishlari — usta va mijoz uchun
    upcomingBookings(userId, fromDate) {
      return db.prepare(`SELECT m.id, m.conv_id, m.meta, m.created_at,
          CASE WHEN c.client_id = ? THEN ms.name ELSE cl.name END AS other_name
        FROM messages m JOIN conversations c ON c.id = m.conv_id
        JOIN users cl ON cl.id = c.client_id JOIN users ms ON ms.id = c.master_id
        WHERE m.kind = 'booking' AND (c.client_id = ? OR c.master_id = ?)
          AND json_extract(m.meta, '$.status') IN ('pending', 'accepted')
          AND json_extract(m.meta, '$.date') >= ?
        ORDER BY json_extract(m.meta, '$.date'), json_extract(m.meta, '$.time') LIMIT 50`)
        .all(userId, userId, userId, fromDate).map((r) => ({ ...r, meta: JSON.parse(r.meta) }));
    },

    cleanup() {
      const t = now();
      db.prepare('DELETE FROM sessions WHERE created_at < ?').run(t - 30 * 86400000);
      db.prepare('DELETE FROM otp_codes WHERE expires_at < ?').run(t);
      db.prepare('DELETE FROM login_nonces WHERE expires_at < ?').run(t);
    },

    // ---------------- admin
    ensureAdmin() {
      const f = s.userByPhone.get('admin', 'admin');
      if (f) return s.userById.get(f.id);
      const id = randomUUID();
      s.insertUser.run(id, 'admin', 'Administrator', 'admin', null, null, null, 0, now());
      return s.userById.get(id);
    },
    stats() {
      const one = (sql, ...a) => db.prepare(sql).get(...a);
      const dayAgo = now() - 86400000;
      const bookings = db.prepare("SELECT json_extract(meta, '$.status') AS st, COUNT(*) n, COALESCE(SUM(json_extract(meta,'$.price')),0) sum FROM messages WHERE kind = 'booking' GROUP BY st").all();
      const daily = db.prepare(`SELECT strftime('%Y-%m-%d', created_at / 1000, 'unixepoch', 'localtime') d, COUNT(*) n
        FROM messages WHERE created_at > ? GROUP BY d ORDER BY d`).all(now() - 14 * 86400000);
      return {
        clients: one("SELECT COUNT(*) n FROM users WHERE role = 'client'").n,
        masters: one("SELECT COUNT(*) n FROM users WHERE role = 'master'").n,
        conversations: one('SELECT COUNT(*) n FROM conversations').n,
        messages: one('SELECT COUNT(*) n FROM messages').n,
        messages24h: one('SELECT COUNT(*) n FROM messages WHERE created_at > ?', dayAgo).n,
        looks: one("SELECT COUNT(*) n FROM messages WHERE kind = 'look'").n,
        bookings: Object.fromEntries(bookings.map((b) => [b.st, { count: b.n, sum: b.sum }])),
        daily,
      };
    },
    users(role) {
      return db.prepare(`SELECT u.id, u.role, u.name, u.phone, u.specialty, u.rating, u.is_demo, u.created_at,
          (SELECT COUNT(*) FROM conversations c WHERE c.client_id = u.id OR c.master_id = u.id) AS convs
        FROM users u WHERE u.role = ? ORDER BY u.created_at DESC`).all(role);
    },
    createMaster({ name, phone, specialty, bio }) {
      if (s.userByPhone.get(phone, 'master')) throw Object.assign(new Error('Bu raqamli usta allaqachon bor'), { status: 409 });
      const id = randomUUID();
      s.insertUser.run(id, 'master', name, phone, specialty || null, bio || null, null, 0, now());
      return s.userById.get(id);
    },
    updateMaster(id, { name, specialty, bio, rating }) {
      db.prepare(`UPDATE users SET name = COALESCE(?, name), specialty = COALESCE(?, specialty), bio = COALESCE(?, bio),
        rating = COALESCE(?, rating) WHERE id = ? AND role = 'master'`).run(name ?? null, specialty ?? null, bio ?? null, rating ?? null, id);
      return s.userById.get(id);
    },
    deleteUser(id) {
      // Foydalanuvchi va unga tegishli barcha ma'lumotlar (shaxsiy ma'lumotlarni o'chirish huquqi).
      // Qaytaradi: diskdan o'chirilishi kerak bo'lgan yuklangan rasmlar ro'yxati.
      const files = db.prepare(`SELECT json_extract(meta, '$.url') AS a, json_extract(meta, '$.image') AS b FROM messages
        WHERE kind IN ('image', 'look') AND conv_id IN (SELECT id FROM conversations WHERE client_id = ? OR master_id = ?)`)
        .all(id, id).flatMap((r) => [r.a, r.b]).filter(Boolean)
        .concat(db.prepare('SELECT image FROM portfolio WHERE master_id = ?').all(id).map((r) => r.image));
      db.exec('BEGIN');
      try {
        const convs = 'SELECT id FROM conversations WHERE client_id = ? OR master_id = ?';
        const orders = `SELECT id FROM orders WHERE booking_id IN (SELECT id FROM messages WHERE conv_id IN (${convs}))`;
        db.prepare(`DELETE FROM payme_txns WHERE order_id IN (${orders})`).run(id, id);
        db.prepare(`DELETE FROM click_txns WHERE order_id IN (${orders})`).run(id, id);
        db.prepare(`DELETE FROM orders WHERE booking_id IN (SELECT id FROM messages WHERE conv_id IN (${convs}))`).run(id, id);
        db.prepare(`DELETE FROM messages WHERE conv_id IN (${convs})`).run(id, id);
        db.prepare('DELETE FROM push_subs WHERE user_id = ?').run(id);
        db.prepare('DELETE FROM portfolio WHERE master_id = ?').run(id);
        db.prepare('DELETE FROM conversations WHERE client_id = ? OR master_id = ?').run(id, id);
        db.prepare('DELETE FROM sessions WHERE user_id = ?').run(id);
        db.prepare("DELETE FROM users WHERE id = ? AND role != 'admin'").run(id);
        db.exec('COMMIT');
      } catch (e) { db.exec('ROLLBACK'); throw e; }
      return files;
    },
    bookings() {
      return db.prepare(`SELECT m.id, m.meta, m.created_at, cl.name AS client, ms.name AS master
        FROM messages m JOIN conversations c ON c.id = m.conv_id
        JOIN users cl ON cl.id = c.client_id JOIN users ms ON ms.id = c.master_id
        WHERE m.kind = 'booking' ORDER BY m.created_at DESC LIMIT 200`).all().map((r) => ({ ...r, meta: JSON.parse(r.meta) }));
    },
    // ---------------- parvarish videolari
    careVideos: () => s.careAll.all(),
    careUpsert(v) {
      s.careUpsert.run(randomUUID(), v.topic, v.youtube_id, v.title, v.channel ?? null, v.views ?? null, v.likes ?? null,
        v.comments ?? null, v.published_at ?? null, v.source ?? 'manual', now());
    },
    careDelete: (id) => s.careDelete.run(id),
    carePin: (id, pinned) => s.carePin.run(pinned ? 1 : 0, id),
    careClearApi: (topic) => s.careClearApi.run(topic),

    updateMeta(id, meta) {
      s.updateMeta.run(JSON.stringify(meta), id);
      return parseMsg(s.msg.get(id));
    },
  };
}
