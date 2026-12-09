// MIRRA chat serveri: usta ↔ mijoz real vaqtli suhbat.
// Node.js (http + ws) + SQLite (node:sqlite, qo'shimcha bog'liqliksiz).
// Imkoniyatlar: matn, rasm (ko'zgudan surat), "obraz kartasi" (aniq retsept),
// band qilish taklifi (usta vaqt/narx taklif qiladi, mijoz tasdiqlaydi),
// "yozmoqda…" ko'rsatkichi, o'qildi belgisi, onlayn holat, o'qilmaganlar soni.

import http from 'node:http';
import { randomBytes, randomUUID, randomInt, timingSafeEqual, createHash } from 'node:crypto';
import { readFile, writeFile, mkdir, unlink, copyFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { WebSocketServer } from 'ws';
import '../scripts/check-node.mjs';
import { TOPICS, fetchTopic, parseYoutubeId, fetchVideoStats, usefulness } from './youtube.js';
import { sendSms, smsConfigured } from './sms.js';
import { telegramConfigured, botUsername, startBot, tgSend, tgEscape } from './telegram.js';
import { initPush, sendPush } from './push.js';
import { paymentConfig, depositAmount, paymentUrl, handlePayme, handleClick } from './payments.js';
import { tr, langOf, NOTE } from './i18n.js';
import { SERVICES, STYLES, workHours, daySlots, isDate, isTime, toMin, tashkentNow, addDays, serviceById } from './salon.js';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT ?? 8787);
const DIST = path.join(ROOT, '..', 'dist');
const UPLOADS = process.env.UPLOADS_DIR || path.join(ROOT, 'uploads');
await mkdir(UPLOADS, { recursive: true });
const PROD = process.env.NODE_ENV === 'production';
// DEMO_MODE=1: SMS ulanmagan bo'lsa ham kirish kodi ekranda ko'rsatiladi (taqdimot uchun; haqiqiy foydalanuvchilar uchun o'chiring)
const DEV_OTP = !smsConfigured() && (!PROD || process.env.DEMO_MODE === '1');
const PUBLIC_URL = (process.env.PUBLIC_URL || `http://localhost:${PORT}`).replace(/\/$/, '');

// db.js "node:sqlite" ni yuklaydi — Node versiyasi tekshirilgandan keyin dinamik import
const { openDb } = await import('./db.js');
const db = openDb(process.env.DB_PATH || path.join(ROOT, 'mirra.db'));
const VAPID_PUBLIC = initPush(process.env.VAPID_FILE || path.join(ROOT, 'vapid.json'));
const OTP_SECRET = process.env.OTP_SECRET || randomBytes(16).toString('hex');
const YT_KEY = process.env.YOUTUBE_API_KEY || '';
const ADMIN_CODE = process.env.ADMIN_CODE || 'mirra-admin';
if (!process.env.ADMIN_CODE) console.warn('⚠  ADMIN_CODE o\'rnatilmagan — dev uchun "mirra-admin" ishlatilmoqda. Productionda albatta o\'zgartiring!');

// ------------------------------------------------------------------ yordamchilar
// Xavfsizlik sarlavhalari: CSP, clickjacking, MIME-sniffing, kamera faqat o'z saytimizda
const CSP = [
  "default-src 'self'",
  "script-src 'self' 'wasm-unsafe-eval'",          // MediaPipe WebAssembly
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
].join('; ');
const SECURITY_HEADERS = {
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'permissions-policy': 'camera=(self), microphone=(), geolocation=(), payment=()',
  'x-frame-options': 'DENY',
  ...(process.env.NODE_ENV === 'production' ? { 'strict-transport-security': 'max-age=31536000; includeSubDomains' } : {}),
};
const json = (res, code, data) => {
  if (data && typeof data.error === 'string' && res.lang === 'ru') data = { ...data, error: tr(data.error, 'ru') };
  res.writeHead(code, { ...SECURITY_HEADERS, 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' });
  res.end(JSON.stringify(data));
};
const readBody = (req, limit) => new Promise((resolve, reject) => {
  const chunks = [];
  let size = 0;
  req.on('data', (c) => {
    size += c.length;
    if (size > limit) { reject(Object.assign(new Error('too_large'), { code: 413 })); req.destroy(); return; }
    chunks.push(c);
  });
  req.on('end', () => resolve(Buffer.concat(chunks)));
  req.on('error', reject);
});
const adminAttempts = new Map();
const safeEqual = (a, b) => {
  const h = (x) => createHash('sha256').update(String(x)).digest();
  return timingSafeEqual(h(a), h(b));
};
// Haqiqiy mijoz IP: Render/Caddy proksi ortida hamma so'rov bitta proksi IP'dan keladi —
// aks holda rate-limit hammaga birdan ishlaydi. TRUST_PROXY=1 (Render'da avtomatik) bo'lsa, proksi qo'shgan oxirgi manzilni olamiz.
const TRUST_PROXY = process.env.TRUST_PROXY === '1' || (process.env.TRUST_PROXY !== '0' && Boolean(process.env.RENDER));
const clientIp = (req) => {
  if (TRUST_PROXY) {
    const tc = String(req.headers['true-client-ip'] ?? '').trim();
    if (tc) return tc.slice(0, 64);
    const xff = String(req.headers['x-forwarded-for'] ?? '').split(',').map((x) => x.trim()).filter(Boolean);
    if (xff.length) return xff[xff.length - 1].slice(0, 64);
  }
  return req.socket.remoteAddress ?? '?';
};
const authUser = (token) => (token ? db.userByToken(token) : null);
const bearer = (req) => (req.headers.authorization ?? '').replace(/^Bearer\s+/i, '') || null;
// Telefonni bir xil ko'rinishga keltirish: "90 123 45 67", "998901234567" -> "+998901234567"
const normPhone = (raw) => {
  let d = String(raw ?? '').replace(/[^\d]/g, '');
  if (d.length === 9) d = '998' + d;
  return d ? '+' + d : '';
};
const readJson = async (req, limit = 10_000) => JSON.parse((await readBody(req, limit)).toString() || '{}');
const otpHash = (phone, code) => createHash('sha256').update(`${OTP_SECRET}:${phone}:${code}`).digest('hex');
const GENERIC_ERROR = "Xatolik yuz berdi. Qayta urinib ko'ring.";
const BOOKING_PAST = "O'tib ketgan sanaga yozib bo'lmaydi.";
const BOOKING_BUSY_MASTER = 'Bu vaqtda sizda boshqa tasdiqlangan yozilish bor.';
const BOOKING_BUSY_CLIENT = "Afsuski, bu vaqt band bo'lib qoldi. Ustadan boshqa vaqt so'rang.";
const tashkentToday = () => new Date(Date.now() + 5 * 3600_000).toISOString().slice(0, 10); // UTC+5
// clientId — mijoz "yuborilmoqda…" holatidagi xabarni olib tashlashi uchun
const wsError = (ws, me, msg, clientId) => ws.send(JSON.stringify({ type: 'error', error: tr(msg, db.langOf(me.id)), clientId: clientId || undefined }));
const PAID_CANCEL = "Oldindan to'langan yozilishni salon administratori orqali bekor qiling.";
const CONSENT_REQUIRED = 'Davom etish uchun maxfiylik siyosatiga rozilik bering.';
const MASTER_NOT_FOUND = 'Bu raqam ustalar ro\'yxatida yo\'q. Salon administratoriga murojaat qiling.';
// Oddiy xotiradagi rate-limit (bitta server nusxasi uchun yetarli)
const buckets = new Map();
function rateOk(key, max, windowMs) {
  const now = Date.now();
  const b = buckets.get(key) ?? { n: 0, reset: now + windowMs };
  if (now > b.reset) { b.n = 0; b.reset = now + windowMs; }
  b.n++;
  buckets.set(key, b);
  return b.n <= max;
}
setInterval(() => { const now = Date.now(); for (const [k, b] of buckets) if (now > b.reset) buckets.delete(k); }, 600_000).unref();

// Suhbatlar o'chirilganda — ulardagi rasmlarni diskdan ham o'chiramiz
async function removeUploads(urls = []) {
  for (const u of urls) {
    const name = path.basename(String(u));
    if (/^[\w-]+\.(png|jpg|webp)$/.test(name)) await unlink(path.join(UPLOADS, name)).catch(() => {});
  }
}

function finishLogin(res, { role, phone, name, specialty, tgChatId, lang }) {
  const user = db.upsertUser({ role, phone, name, specialty });
  db.setLang(user.id, lang);
  if (tgChatId) db.setTelegram(user.id, tgChatId);
  db.setConsent(user.id); // rozilik login boshlanishida tekshirilgan
  const token = randomBytes(24).toString('hex');
  db.createSession(token, user.id);
  return json(res, 200, { user, token });
}
// eslint-disable-next-line no-control-regex -- boshqaruv belgilarini ataylab olib tashlaymiz
const clean = (s, max) => String(s ?? '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, max);

// Rasm turi magic-bytes bo'yicha (kengaytmaga ishonmaymiz)
function imageType(buf) {
  if (buf[0] === 0x89 && buf[1] === 0x50 && buf[2] === 0x4e && buf[3] === 0x47) return 'png';
  if (buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff) return 'jpg';
  if (buf.slice(0, 4).toString() === 'RIFF' && buf.slice(8, 12).toString() === 'WEBP') return 'webp';
  return null;
}

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml',
  '.wasm': 'application/wasm', '.tflite': 'application/octet-stream', '.task': 'application/octet-stream',
  '.webmanifest': 'application/manifest+json', '.ico': 'image/x-icon',
};

async function serveFile(res, file, cache = 'no-cache') {
  try {
    const data = await readFile(file);
    const type = MIME[path.extname(file)] ?? 'application/octet-stream';
    res.writeHead(200, { ...SECURITY_HEADERS, ...(type.startsWith('text/html') ? { 'content-security-policy': CSP } : {}), 'content-type': type, 'cache-control': cache });
    res.end(data);
  } catch {
    json(res, 404, { error: 'not_found' });
  }
}

// ------------------------------------------------------------------ HTTP API
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  const p = url.pathname;
  res.lang = langOf(req);
  try {
    // ================= KIRISH =================
    // Qaysi usullar yoqilgan: Telegram (bepul), SMS (Eskiz), dev (kod ekranda)
    if (req.method === 'GET' && p === '/api/auth/methods') {
      return json(res, 200, { telegram: telegramConfigured(), bot: botUsername() ?? null, sms: smsConfigured() || DEV_OTP, dev: DEV_OTP });
    }

    // 1-qadam: SMS kod so'rash
    if (req.method === 'POST' && p === '/api/auth/request') {
      const b = await readJson(req);
      if (b.consent !== true) return json(res, 400, { error: CONSENT_REQUIRED });
      const role = b.role === 'master' ? 'master' : 'client';
      const phone = normPhone(clean(b.phone, 20));
      if (!/^\+998\d{9}$/.test(phone)) return json(res, 400, { error: 'Telefon raqamini +998 XX XXX XX XX ko\'rinishida kiriting' });
      if (!smsConfigured() && !DEV_OTP) return json(res, 503, { error: 'SMS xizmati sozlanmagan. Telegram orqali kiring.' });
      if (role === 'master' && !db.masterExists(phone)) return json(res, 403, { error: MASTER_NOT_FOUND });
      const ip = clientIp(req);
      if (!rateOk(`otp-ip:${ip}`, 10, 3600_000)) return json(res, 429, { error: 'Juda ko\'p so\'rov. Birozdan keyin urinib ko\'ring.' });
      const prev = db.otpGet(phone, role);
      if (prev && Date.now() - prev.created_at < 60_000) return json(res, 429, { error: 'Kodni qayta so\'rash uchun 1 daqiqa kuting', retryIn: Math.ceil((60_000 - (Date.now() - prev.created_at)) / 1000) });
      const code = String(randomInt(100000, 1000000));
      db.otpSave(phone, role, otpHash(phone, code), 5 * 60_000);
      try {
        if (smsConfigured()) await sendSms(phone, `MIRRA: tasdiqlash kodingiz ${code}. Kodni hech kimga bermang.`);
      } catch (e) {
        console.error(e.message);
        return json(res, 502, { error: 'SMS yuborib bo\'lmadi. Telegram orqali kirib ko\'ring.' });
      }
      return json(res, 200, { ok: true, ...(DEV_OTP ? { devCode: code } : {}) });
    }

    // 2-qadam: kodni tekshirish
    if (req.method === 'POST' && p === '/api/auth/verify') {
      const b = await readJson(req);
      const role = b.role === 'master' ? 'master' : 'client';
      const phone = normPhone(clean(b.phone, 20));
      const rec = db.otpGet(phone, role);
      if (!rec || rec.expires_at < Date.now()) return json(res, 400, { error: 'Kod eskirgan. Yangi kod so\'rang.' });
      if (rec.attempts >= 5) { db.otpDelete(phone, role); return json(res, 429, { error: 'Urinishlar tugadi. Yangi kod so\'rang.' }); }
      if (!safeEqual(otpHash(phone, String(b.code ?? '').trim()), rec.code_hash)) {
        db.otpAttempt(phone, role);
        return json(res, 400, { error: `Kod noto'g'ri. Yana ${4 - rec.attempts} ta urinish qoldi.` });
      }
      db.otpDelete(phone, role);
      return finishLogin(res, { role, phone, name: clean(b.name, 60), specialty: clean(b.specialty, 80), lang: res.lang });
    }

    // Telegram orqali kirish (bepul)
    if (req.method === 'POST' && p === '/api/auth/telegram/start') {
      if (!telegramConfigured()) return json(res, 503, { error: 'Telegram bot sozlanmagan' });
      const b = await readJson(req);
      if (b.consent !== true) return json(res, 400, { error: CONSENT_REQUIRED });
      const ip = clientIp(req);
      if (!rateOk(`tg-ip:${ip}`, 20, 3600_000)) return json(res, 429, { error: 'Juda ko\'p so\'rov' });
      const nonce = randomBytes(12).toString('hex');
      db.nonceCreate(nonce, { role: b.role === 'master' ? 'master' : 'client', name: clean(b.name, 60), specialty: clean(b.specialty, 80) }, 10 * 60_000);
      return json(res, 200, { nonce, url: `https://t.me/${botUsername()}?start=${nonce}` });
    }
    if (req.method === 'GET' && p === '/api/auth/telegram/poll') {
      const n = db.nonceGet(String(url.searchParams.get('nonce') ?? ''));
      if (!n) return json(res, 410, { error: 'Havola eskirgan. Qaytadan urinib ko\'ring.' });
      if (!n.phone) return json(res, 202, { pending: true });
      db.nonceDelete(n.nonce);
      if (n.role === 'master' && !db.masterExists(n.phone)) return json(res, 403, { error: MASTER_NOT_FOUND });
      return finishLogin(res, { role: n.role, phone: n.phone, name: n.name, specialty: n.specialty, tgChatId: n.tg_chat_id, lang: res.lang });
    }

    // ================= TO'LOV TIZIMLARI (callback'lar — tashqi serverlardan) =================
    if (req.method === 'POST' && p === '/api/payments/payme') {
      let body;
      try { body = JSON.parse((await readBody(req, 20_000)).toString()); } catch { return json(res, 200, { error: { code: -32700, message: { uz: 'JSON xato', ru: 'Ошибка парсинга', en: 'Parse error' } }, id: null }); }
      return json(res, 200, payme(req.headers.authorization, body));
    }
    const clickStage = p.match(/^\/api\/payments\/click\/(prepare|complete)$/);
    if (req.method === 'POST' && clickStage) {
      const raw = (await readBody(req, 20_000)).toString();
      const ct = req.headers['content-type'] ?? '';
      const f = ct.includes('json') ? JSON.parse(raw || '{}') : Object.fromEntries(new URLSearchParams(raw));
      return json(res, 200, click(clickStage[1], f));
    }
    if (req.method === 'GET' && p === '/api/payments/config') {
      const c = paymentConfig();
      return json(res, 200, { payme: c.payme, click: c.click, depositPercent: c.depositPercent });
    }

    // --- Parvarish moduli (ochiq)
    if (req.method === 'GET' && p === '/api/care') {
      const videos = db.careVideos().map((v) => ({ ...v, score: usefulness(v) }));
      const byTopic = Object.fromEntries(Object.keys(TOPICS).map((t) => [t,
        videos.filter((v) => v.topic === t).sort((a, b) => b.pinned - a.pinned || b.score - a.score)]));
      return json(res, 200, { topics: TOPICS, videos: byTopic, live: Boolean(YT_KEY) });
    }

    // --- Navbat: xizmatlar, bo'sh vaqtlar, jadval (ochiq — ism-familiyalar faqat tegishli odamga)
    if (req.method === 'GET' && p === '/api/services') {
      return json(res, 200, { services: SERVICES, hours: workHours(), today: tashkentNow().date });
    }
    if (req.method === 'GET' && p === '/api/slots') {
      const master = db.user(url.searchParams.get('masterId'));
      const date = url.searchParams.get('date');
      const service = serviceById(url.searchParams.get('service'));
      if (!master || master.role !== 'master') return json(res, 404, { error: 'Usta topilmadi' });
      if (!isDate(date)) return json(res, 400, { error: "Sana yoki vaqt noto'g'ri" });
      const duration = service?.duration ?? 60;
      return json(res, 200, { date, duration, slots: daySlots({ date, duration, busy: db.dayBookings(master.id, date) }) });
    }
    if (req.method === 'GET' && p === '/api/schedule') {
      const me = authUser(bearer(req));
      const today = tashkentNow().date;
      const from = isDate(url.searchParams.get('from')) ? url.searchParams.get('from') : today;
      const days = Math.min(14, Math.max(1, Number(url.searchParams.get('days')) || 7));
      const to = addDays(from, days - 1);
      const masterFilter = url.searchParams.get('masterId');
      const items = db.scheduleRange(from, to)
        .filter((r) => !masterFilter || r.master_id === masterFilter)
        .map((r) => {
          // Usta o'z mijozlarining ismini, mijoz faqat o'zini, admin hammasini ko'radi; boshqalar uchun — "band"
          const mine = me && (r.client_id === me.id || r.master_id === me.id);
          const showName = me && (me.role === 'admin' || r.master_id === me.id);
          return {
            id: r.id, masterId: r.master_id, date: r.meta.date, time: r.meta.time,
            duration: Math.max(15, Number(r.meta.duration) || 60),
            service: mine || me?.role === 'admin' ? r.meta.service : null,
            client: showName ? r.client_name : null,
            mine: Boolean(mine),
          };
        });
      const masters = db.masters().map((m) => ({ id: m.id, name: m.name, specialty: m.specialty }));
      return json(res, 200, { from, to, days: Array.from({ length: days }, (_, i) => addDays(from, i)), hours: workHours(), masters, items });
    }
    // --- Portfolio: ustalar ishlari fasonlar bo'yicha (ochiq)
    if (req.method === 'GET' && p === '/api/portfolio') {
      const category = url.searchParams.get('category'), style = url.searchParams.get('style');
      if (category && !STYLES[category]) return json(res, 400, { error: "Bo'lim yoki fason noto'g'ri" });
      const items = db.portfolioList({ category: category || null, style: style || null, masterId: url.searchParams.get('masterId') || null, limit: 40 });
      return json(res, 200, { items, styles: STYLES });
    }

    // --- Admin kirish (maxfiy kod bilan)
    if (req.method === 'POST' && p === '/api/admin/login') {
      const ip = clientIp(req);
      const att = adminAttempts.get(ip) ?? { n: 0, until: 0 };
      if (att.until > Date.now()) return json(res, 429, { error: 'Juda ko\'p urinish. 15 daqiqadan keyin qayta urinib ko\'ring.' });
      const b = JSON.parse((await readBody(req, 2_000)).toString() || '{}');
      await new Promise((r) => setTimeout(r, 400)); // kod tanlashni sekinlashtirish
      if (typeof b.code !== 'string' || !safeEqual(b.code, ADMIN_CODE)) {
        att.n++;
        if (att.n >= 8) { att.until = Date.now() + 15 * 60_000; att.n = 0; }
        adminAttempts.set(ip, att);
        return json(res, 401, { error: 'Kod noto\'g\'ri' });
      }
      adminAttempts.delete(ip);
      const user = db.ensureAdmin();
      const token = randomBytes(24).toString('hex');
      db.createSession(token, user.id);
      return json(res, 200, { user, token });
    }

    if (p.startsWith('/api/admin/')) {
      const me = authUser(bearer(req));
      if (!me || me.role !== 'admin') return json(res, 403, { error: 'forbidden' });
      return adminRoute(req, res, p, url);
    }

    if (p.startsWith('/api/')) {
      const me = authUser(bearer(req));
      if (!me) return json(res, 401, { error: 'unauthorized' });
      if (req.headers['x-lang'] && me.lang !== res.lang) db.setLang(me.id, res.lang); // bildirishnomalar shu tilda keladi

      if (req.method === 'GET' && p === '/api/me') return json(res, 200, { user: me, telegram: Boolean(db.telegramOf(me.id)) });

      // Yaqin yozilishlar (usta: kimlar keladi; mijoz: qachon boradi)
      if (req.method === 'GET' && p === '/api/bookings') {
        return json(res, 200, { bookings: db.upcomingBookings(me.id, tashkentToday()) });
      }

      // Hisobni butunlay o'chirish (shaxsiy ma'lumotlarni o'chirish huquqi)
      if (req.method === 'DELETE' && p === '/api/me') {
        if (me.role === 'admin') return json(res, 400, { error: 'Admin hisobini o\'chirib bo\'lmaydi' });
        for (const ws of online.get(me.id) ?? []) ws.close(4001, 'deleted');
        await removeUploads(db.deleteUser(me.id));
        return json(res, 200, { ok: true });
      }

      // Web Push obunasi
      if (req.method === 'GET' && p === '/api/push/key') return json(res, 200, { key: VAPID_PUBLIC });
      if (req.method === 'POST' && p === '/api/push/subscribe') {
        const sub = await readJson(req);
        if (typeof sub?.endpoint !== 'string' || !/^https:\/\//.test(sub.endpoint) || !sub.keys?.p256dh || !sub.keys?.auth) return json(res, 400, { error: 'bad_subscription' });
        db.pushSave(me.id, { endpoint: sub.endpoint.slice(0, 1000), keys: { p256dh: String(sub.keys.p256dh).slice(0, 200), auth: String(sub.keys.auth).slice(0, 100) } });
        return json(res, 200, { ok: true });
      }

      // Oldindan to'lov uchun buyurtma
      if (req.method === 'POST' && p === '/api/orders') {
        const b = await readJson(req);
        const provider = b.provider === 'click' ? 'click' : 'payme';
        if (!paymentConfig()[provider]) return json(res, 400, { error: 'Bu to\'lov tizimi hali ulanmagan' });
        const booking = db.message(String(b.bookingId ?? ''));
        const conv = booking && db.conversation(booking.conv_id);
        if (!conv || booking.kind !== 'booking' || conv.client_id !== me.id) return json(res, 404, { error: 'Band qilish topilmadi' });
        if (booking.meta.status !== 'accepted') return json(res, 400, { error: 'Avval band qilishni tasdiqlang' });
        if (!booking.meta.price) return json(res, 400, { error: 'Narx ko\'rsatilmagan' });
        let order = db.orderForBooking(booking.id);
        if (order?.status === 'paid') return json(res, 409, { error: 'Allaqachon to\'langan' });
        if (!order) order = db.createOrder({ bookingId: booking.id, clientId: conv.client_id, masterId: conv.master_id, amount: depositAmount(booking.meta.price) });
        return json(res, 200, { order: { id: order.id, amount: order.amount }, url: paymentUrl(provider, order, `${PUBLIC_URL}/#chat`) });
      }

      // ---- Onlayn navbat: mijoz o'zi vaqt tanlaydi. Bo'sh bo'lsa — darhol tasdiqlanadi, band bo'lsa — bo'sh vaqtlar qaytadi
      if (req.method === 'POST' && p === '/api/appointments') {
        if (me.role !== 'client') return json(res, 403, { error: 'Faqat mijoz navbatga yoziladi' });
        if (!rateOk(`appt:${me.id}`, 12, 3600_000)) return json(res, 429, { error: "Juda ko'p so'rov. Birozdan keyin urinib ko'ring." });
        const b = await readJson(req);
        const master = db.user(b.masterId);
        if (!master || master.role !== 'master') return json(res, 404, { error: 'Usta topilmadi' });
        const service = serviceById(b.service);
        if (!service) return json(res, 400, { error: 'Xizmatni tanlang' });
        const date = String(b.date ?? ''), time = String(b.time ?? '');
        if (!isDate(date) || !isTime(time)) return json(res, 400, { error: "Sana yoki vaqt noto'g'ri" });
        const now = tashkentNow();
        if (date < now.date || (date === now.date && toMin(time) < now.minute + 30)) return json(res, 400, { error: "Bu vaqt allaqachon o'tib ketgan" });
        if (date > addDays(now.date, 60)) return json(res, 400, { error: 'Juda uzoq sana (60 kungacha)' });
        const hours = workHours();
        if (toMin(time) < toMin(hours.start) || toMin(time) + service.duration > toMin(hours.end) || (toMin(time) - toMin(hours.start)) % hours.step) {
          return json(res, 400, { error: "Bu vaqt ish vaqtiga to'g'ri kelmaydi" });
        }
        if (db.bookingConflict(master.id, date, time, service.duration)) {
          const free = daySlots({ date, duration: service.duration, busy: db.dayBookings(master.id, date), hours }).filter((x) => x.free).map((x) => x.time);
          return json(res, 409, { error: 'Bu vaqt band', free });
        }
        const conv = db.openConversation(me.id, master.id);
        const note = clean(b.note, 300);
        const msg = db.addMessage({
          convId: conv.id, senderId: me.id, kind: 'booking', body: note,
          meta: { date, time, service: service.name, serviceId: service.id, duration: service.duration, price: 0, status: 'accepted', self: true },
        });
        sendTo(me.id, { type: 'message', message: msg });
        sendTo(master.id, { type: 'message', message: msg });
        if (!online.has(master.id)) {
          const L = NOTE[db.langOf(master.id)] ?? NOTE.uz;
          notifyOffline(master.id, me, { kind: 'text', conv_id: conv.id, body: L.appointment(date, time, service.name) });
        }
        return json(res, 200, { ok: true, booking: msg, conversation: conv });
      }
      const ca = p.match(/^\/api\/appointments\/([\w-]+)\/cancel$/);
      if (req.method === 'POST' && ca) {
        const msg = db.message(ca[1]);
        const c = msg && db.conversation(msg.conv_id);
        if (!c || msg.kind !== 'booking' || (c.client_id !== me.id && c.master_id !== me.id)) return json(res, 404, { error: 'Band qilish topilmadi' });
        if (!['accepted', 'pending'].includes(msg.meta.status)) return json(res, 400, { error: 'Band qilish topilmadi' });
        if (msg.meta.date < tashkentNow().date) return json(res, 400, { error: "Bu vaqt allaqachon o'tib ketgan" });
        if (msg.meta.payment?.status === 'paid') return json(res, 400, { error: PAID_CANCEL });
        const updated = db.updateMeta(msg.id, { ...msg.meta, status: 'cancelled', cancelledBy: me.role });
        const other = c.client_id === me.id ? c.master_id : c.client_id;
        sendTo(me.id, { type: 'message_update', message: updated });
        sendTo(other, { type: 'message_update', message: updated });
        if (!online.has(other)) {
          const L = NOTE[db.langOf(other)] ?? NOTE.uz;
          notifyOffline(other, me, { kind: 'text', conv_id: c.id, body: L.cancelled(msg.meta.date, msg.meta.time) });
        }
        return json(res, 200, { ok: true, booking: updated });
      }

      // ---- Portfolio: usta o'z ishini fasonga biriktiradi
      if (req.method === 'POST' && p === '/api/portfolio') {
        if (me.role !== 'master') return json(res, 403, { error: "Faqat usta ish qo'sha oladi" });
        const b = await readJson(req);
        const category = String(b.category ?? ''), style = String(b.style ?? '');
        if (!STYLES[category]?.includes(style)) return json(res, 400, { error: "Bo'lim yoki fason noto'g'ri" });
        const image = String(b.image ?? '');
        if (!/^\/uploads\/[\w-]+\.(png|jpg|webp)$/.test(image) || !existsSync(path.join(UPLOADS, path.basename(image)))) return json(res, 400, { error: 'Rasm topilmadi' });
        if (db.portfolioCount(me.id) >= 60) return json(res, 400, { error: "Portfolio to'ldi (60 ta ishgacha)" });
        // O'z nusxamiz: portfoliodan o'chirilganda suhbatdagi asl rasm saqlanib qoladi
        let own = image;
        if (db.uploadInUse(image)) {
          own = `/uploads/${randomUUID()}${path.extname(image)}`;
          await copyFile(path.join(UPLOADS, path.basename(image)), path.join(UPLOADS, path.basename(own)));
        }
        return json(res, 200, { item: db.portfolioAdd({ masterId: me.id, category, style, image: own, caption: clean(b.caption, 140) }) });
      }
      const pd = p.match(/^\/api\/portfolio\/([\w-]+)$/);
      if (req.method === 'DELETE' && pd) {
        const item = db.portfolioGet(pd[1]);
        if (!item) return json(res, 404, { error: 'Rasm topilmadi' });
        if (item.master_id !== me.id && me.role !== 'admin') return json(res, 403, { error: "Ruxsat yo'q" });
        db.portfolioDelete(item.id);
        await removeUploads([item.image]);
        return json(res, 200, { ok: true });
      }

      if (req.method === 'GET' && p === '/api/masters') {
        return json(res, 200, { masters: db.masters().map((m) => ({ ...m, online: online.has(m.id) })) });
      }

      if (req.method === 'GET' && p === '/api/conversations') {
        const list = db.conversationsFor(me).map((c) => ({ ...c, online: online.has(c.other.id) }));
        return json(res, 200, { conversations: list });
      }

      if (req.method === 'POST' && p === '/api/conversations') {
        const b = JSON.parse((await readBody(req, 2_000)).toString() || '{}');
        if (me.role !== 'client') return json(res, 403, { error: 'Faqat mijoz yangi suhbat ochadi' });
        const master = db.user(b.masterId);
        if (!master || master.role !== 'master') return json(res, 404, { error: 'Usta topilmadi' });
        return json(res, 200, { conversation: db.openConversation(me.id, master.id) });
      }

      const m = p.match(/^\/api\/conversations\/([\w-]+)\/messages$/);
      if (req.method === 'GET' && m) {
        const conv = db.conversation(m[1]);
        if (!conv || (conv.client_id !== me.id && conv.master_id !== me.id)) return json(res, 404, { error: 'not_found' });
        const before = url.searchParams.get('before');
        return json(res, 200, { messages: db.messages(conv.id, before ? Number(before) : null, 50) });
      }

      if (req.method === 'POST' && p === '/api/upload') {
        if (!rateOk(`upload:${me.id}`, 40, 3600_000)) return json(res, 429, { error: 'Juda ko\'p rasm yuklandi. Birozdan keyin urinib ko\'ring.' });
        const buf = await readBody(req, 6 * 1024 * 1024);
        const type = imageType(buf);
        if (!type) return json(res, 415, { error: 'Faqat PNG, JPEG yoki WEBP rasm' });
        const name = `${randomUUID()}.${type}`;
        await writeFile(path.join(UPLOADS, name), buf);
        return json(res, 200, { url: `/uploads/${name}` });
      }
      return json(res, 404, { error: 'not_found' });
    }

    if (req.method === 'GET' && p.startsWith('/uploads/')) {
      const name = path.basename(p);
      if (!/^[\w-]+\.(png|jpg|webp)$/.test(name)) return json(res, 404, { error: 'not_found' });
      return serveFile(res, path.join(UPLOADS, name), 'public, max-age=31536000, immutable');
    }

    // Production: Vite build (dist) ni beramiz
    if (req.method === 'GET' && existsSync(DIST)) {
      const file = path.join(DIST, path.normalize(p).replace(/^(\.\.[/\\])+/, ''));
      if (p === '/admin' || p === '/admin/') return serveFile(res, path.join(DIST, 'admin.html'));
      if (p === '/privacy' || p === '/privacy/') return serveFile(res, path.join(DIST, 'privacy.html'));
      if (file.startsWith(DIST) && existsSync(file) && !file.endsWith(path.sep) && !file.endsWith(DIST)) {
        // Vite xeshli fayllar va AI modellar o'zgarmaydi — uzoq kesh; HTML va sw.js — har doim yangi
        const immutable = /^\/(assets|models|wasm)\//.test(p);
        return serveFile(res, file, immutable ? 'public, max-age=31536000, immutable' : 'no-cache');
      }
      return serveFile(res, path.join(DIST, 'index.html'));
    }
    json(res, 404, { error: 'not_found' });
  } catch (e) {
    if (e.code === 413) return json(res, 413, { error: 'Fayl juda katta (6 MB gacha)' });
    if (e instanceof SyntaxError) return json(res, 400, { error: 'bad_json' });
    console.error(e);
    json(res, 500, { error: 'server_error' });
  }
});

// ------------------------------------------------------------------ ADMIN API
async function adminRoute(req, res, p, url) {
  const body = async () => JSON.parse((await readBody(req, 20_000)).toString() || '{}');
  if (req.method === 'GET' && p === '/api/admin/stats') {
    return json(res, 200, { ...db.stats(), online: online.size, youtube: Boolean(YT_KEY) });
  }
  if (req.method === 'GET' && p === '/api/admin/users') {
    const role = url.searchParams.get('role') === 'master' ? 'master' : 'client';
    return json(res, 200, { users: db.users(role).map((u) => ({ ...u, online: online.has(u.id) })) });
  }
  if (req.method === 'POST' && p === '/api/admin/masters') {
    const b = await body();
    const name = clean(b.name, 60), phone = normPhone(clean(b.phone, 20));
    if (!name || phone.length < 7) return json(res, 400, { error: 'Ism va telefon kerak' });
    try {
      return json(res, 200, { user: db.createMaster({ name, phone, specialty: clean(b.specialty, 80), bio: clean(b.bio, 300) }) });
    } catch (e) { return json(res, e.status ?? 500, { error: e.message }); }
  }
  let m = p.match(/^\/api\/admin\/users\/([\w-]+)$/);
  if (m && req.method === 'PATCH') {
    const b = await body();
    const rating = b.rating == null ? null : Math.max(0, Math.min(5, Number(b.rating)));
    return json(res, 200, { user: db.updateMaster(m[1], { name: b.name ? clean(b.name, 60) : null, specialty: b.specialty ? clean(b.specialty, 80) : null, bio: b.bio ? clean(b.bio, 300) : null, rating }) });
  }
  if (m && req.method === 'DELETE') {
    for (const ws of online.get(m[1]) ?? []) ws.close(4001, 'deleted');
    await removeUploads(db.deleteUser(m[1]));
    return json(res, 200, { ok: true });
  }
  if (req.method === 'GET' && p === '/api/admin/bookings') return json(res, 200, { bookings: db.bookings() });

  if (req.method === 'GET' && p === '/api/admin/care') {
    return json(res, 200, { topics: TOPICS, videos: db.careVideos().map((v) => ({ ...v, score: usefulness(v) })), youtube: Boolean(YT_KEY) });
  }
  if (req.method === 'POST' && p === '/api/admin/care') {
    const b = await body();
    const id = parseYoutubeId(b.url);
    if (!id) return json(res, 400, { error: 'YouTube havolasi noto\'g\'ri' });
    if (!TOPICS[b.topic]) return json(res, 400, { error: 'Mavzuni tanlang' });
    let stats = null;
    if (YT_KEY) { try { stats = await fetchVideoStats(id, YT_KEY); } catch (e) { console.warn(e.message); } }
    db.careUpsert({
      topic: b.topic, youtube_id: id, source: 'manual',
      title: stats?.title ?? (clean(b.title, 200) || 'YouTube video'),
      channel: stats?.channel ?? (clean(b.channel, 100) || null),
      views: stats?.views ?? null, likes: stats?.likes ?? null, comments: stats?.comments ?? null, published_at: stats?.published_at ?? null,
    });
    return json(res, 200, { ok: true, withStats: Boolean(stats) });
  }
  if (req.method === 'POST' && p === '/api/admin/care/sync') {
    if (!YT_KEY) return json(res, 400, { error: 'YOUTUBE_API_KEY o\'rnatilmagan. README dagi yo\'riqnomaga qarang.' });
    const result = {};
    for (const topic of Object.keys(TOPICS)) {
      try {
        const vids = await fetchTopic(topic, YT_KEY);
        db.careClearApi(topic);
        vids.forEach((v) => db.careUpsert(v));
        result[topic] = vids.length;
      } catch (e) { result[topic] = `xato: ${e.message}`; }
    }
    return json(res, 200, { result });
  }
  m = p.match(/^\/api\/admin\/care\/([\w-]+)$/);
  if (m && req.method === 'DELETE') { db.careDelete(m[1]); return json(res, 200, { ok: true }); }
  if (m && req.method === 'PATCH') { const b = await body(); db.carePin(m[1], !!b.pinned); return json(res, 200, { ok: true }); }
  return json(res, 404, { error: 'not_found' });
}

// ------------------------------------------------------------------ WebSocket
const wss = new WebSocketServer({ server, path: '/ws', maxPayload: 64 * 1024 });
/** userId -> Set<WebSocket> (bir foydalanuvchi bir nechta qurilmada bo'lishi mumkin) */
const online = new Map();

const sendTo = (userId, msg) => {
  const data = JSON.stringify(msg);
  for (const ws of online.get(userId) ?? []) if (ws.readyState === 1) ws.send(data);
};
const peersOf = (userId) => db.contactsOf(userId);
const broadcastPresence = (userId, isOnline) => {
  for (const peer of peersOf(userId)) sendTo(peer, { type: 'presence', userId, online: isOnline });
};

const KINDS = new Set(['text', 'image', 'look', 'booking']);

wss.on('connection', (ws, req) => {
  const token = new URL(req.url, 'http://x').searchParams.get('token');
  const me = authUser(token);
  if (!me) { ws.close(4001, 'unauthorized'); return; }

  if (!online.has(me.id)) { online.set(me.id, new Set()); broadcastPresence(me.id, true); }
  online.get(me.id).add(ws);
  ws.isAlive = true;
  ws.on('pong', () => (ws.isAlive = true));

  // Oddiy rate-limit: 20 xabar / 10 soniya
  let bucket = 20;
  const refill = setInterval(() => (bucket = Math.min(20, bucket + 2)), 1000);

  // Har qanday kutilmagan xato faqat shu xabarni rad etadi — server yiqilmaydi
  ws.on('message', (raw) => {
    try { onMessage(raw); } catch (e) {
      console.error('ws xatosi:', e);
      try { ws.send(JSON.stringify({ type: 'error', error: tr(GENERIC_ERROR, db.langOf(me.id)) })); } catch {}
    }
  });
  function onMessage(raw) {
    let ev;
    try { ev = JSON.parse(raw); } catch { return; }
    if (!ev || typeof ev !== 'object') return;
    const conv = ev.convId ? db.conversation(ev.convId) : null;
    const inConv = conv && (conv.client_id === me.id || conv.master_id === me.id);
    const other = inConv ? (conv.client_id === me.id ? conv.master_id : conv.client_id) : null;

    if (ev.type === 'send' && inConv) {
      if (--bucket < 0) return wsError(ws, me, 'Juda tez yozyapsiz, biroz kuting', ev.clientId);
      const kind = KINDS.has(ev.kind) ? ev.kind : 'text';
      if (kind === 'booking' && me.role !== 'master') return;
      const body = clean(ev.body, 2000);
      let meta = null;
      if (kind === 'image') {
        const u = String(ev.meta?.url ?? '');
        if (!/^\/uploads\/[\w-]+\.(png|jpg|webp)$/.test(u)) return;
        meta = { url: u };
      } else if (kind === 'look') {
        meta = sanitizeLook(ev.meta);
      } else if (kind === 'booking') {
        meta = {
          date: clean(ev.meta?.date, 10), time: clean(ev.meta?.time, 5),
          service: clean(ev.meta?.service, 80), price: Math.max(0, Math.min(1e9, Number(ev.meta?.price) || 0)),
          duration: Math.max(0, Math.min(600, Number(ev.meta?.duration) || 0)), status: 'pending',
        };
        if (!/^\d{4}-\d{2}-\d{2}$/.test(meta.date) || !/^\d{2}:\d{2}$/.test(meta.time)) return;
        if (meta.date < tashkentToday()) return wsError(ws, me, BOOKING_PAST, ev.clientId);
        if (db.bookingConflict(conv.master_id, meta.date, meta.time, meta.duration)) return wsError(ws, me, BOOKING_BUSY_MASTER, ev.clientId);
      }
      if (!body && kind === 'text') return;
      const msg = db.addMessage({ convId: conv.id, senderId: me.id, kind, body, meta, clientId: clean(ev.clientId, 40) });
      sendTo(me.id, { type: 'message', message: msg });
      sendTo(other, { type: 'message', message: msg });
      if (!online.has(other)) notifyOffline(other, me, msg);
    }

    if (ev.type === 'typing' && inConv) sendTo(other, { type: 'typing', convId: conv.id, userId: me.id });

    if (ev.type === 'read' && inConv) {
      const at = db.markRead(conv.id, me.id);
      if (at) sendTo(other, { type: 'read', convId: conv.id, userId: me.id, at });
    }

    if (ev.type === 'booking_reply') {
      const msg = db.message(ev.messageId);
      const c = msg && db.conversation(msg.conv_id);
      if (!c || c.client_id !== me.id || msg.kind !== 'booking' || msg.meta.status !== 'pending') return;
      // Tasdiqlashdan oldin: shu orada ustaning bu vaqti band bo'lib qolmaganmi?
      if (ev.accept && db.bookingConflict(c.master_id, msg.meta.date, msg.meta.time, msg.meta.duration, msg.id)) return wsError(ws, me, BOOKING_BUSY_CLIENT);
      const updated = db.updateMeta(msg.id, { ...msg.meta, status: ev.accept ? 'accepted' : 'declined' });
      sendTo(c.client_id, { type: 'message_update', message: updated });
      sendTo(c.master_id, { type: 'message_update', message: updated });
    }
  }

  ws.on('close', () => {
    clearInterval(refill);
    const set = online.get(me.id);
    set?.delete(ws);
    if (set && set.size === 0) { online.delete(me.id); broadcastPresence(me.id, false); }
  });
});

// ------------------------------------------------------------------ BILDIRISHNOMALAR (bepul: Web Push + Telegram)
async function notifyOffline(userId, from, msg) {
  const L = NOTE[db.langOf(userId)] ?? NOTE.uz;
  const text = L[msg.kind] ?? msg.body.slice(0, 120);
  for (const sub of db.pushSubs(userId)) {
    const r = await sendPush(sub, { title: from.name, body: text, url: '/#chat', tag: msg.conv_id });
    if (r === 'gone') db.pushDelete(sub.endpoint);
  }
  const chat = db.telegramOf(userId);
  if (chat && telegramConfigured()) tgSend(chat, `💬 <b>${tgEscape(from.name)}</b>: ${tgEscape(text)}\n\n${PUBLIC_URL}/#chat`);
}

// To'lov tasdiqlanganda: band qilish kartasini yangilaymiz va ustaga xabar beramiz
function onPaid(order) {
  const booking = db.message(order.booking_id);
  if (!booking) return;
  const updated = db.updateMeta(booking.id, { ...booking.meta, payment: { status: 'paid', amount: order.amount, provider: order.provider, at: order.paid_at } });
  for (const uid of [order.client_id, order.master_id]) sendTo(uid, { type: 'message_update', message: updated });
  const client = db.user(order.client_id);
  const L = NOTE[db.langOf(order.master_id)] ?? NOTE.uz;
  const note = { id: 'paid', kind: 'text', conv_id: booking.conv_id, body: L.paid(order.amount.toLocaleString('ru-RU')) };
  if (!online.has(order.master_id)) notifyOffline(order.master_id, client ?? { name: L.client }, note);
}
const payme = handlePayme({ db, onPaid });
const click = handleClick({ db, onPaid });

function sanitizeLook(m = {}) {
  const hex = (v) => (/^#[0-9a-f]{6}$/i.test(v) ? v : null);
  const out = { items: [] };
  for (const it of (Array.isArray(m.items) ? m.items : []).slice(0, 8)) {
    out.items.push({ label: clean(it.label, 40), value: clean(it.value, 120), color: hex(it.color) });
  }
  const u = String(m.image ?? '');
  if (/^\/uploads\/[\w-]+\.(png|jpg|webp)$/.test(u)) out.image = u;
  return out;
}

// O'lik ulanishlarni tozalash
setInterval(() => {
  for (const ws of wss.clients) {
    if (!ws.isAlive) { ws.terminate(); continue; }
    ws.isAlive = false;
    ws.ping();
  }
}, 30_000);

startBot({ db, normPhone, publicUrl: PUBLIC_URL });
// Eskirgan sessiyalar, kodlar va kirish havolalarini tozalash (har 6 soatda)
db.cleanup();
setInterval(() => db.cleanup(), 6 * 3600_000).unref();
server.listen(PORT, () => console.log(`MIRRA serveri: http://localhost:${PORT}`));

// To'g'ri to'xtash (Docker, systemd)
for (const sig of ['SIGINT', 'SIGTERM']) process.on(sig, () => { server.close(); process.exit(0); });
// Kutilmagan va'da xatolarini log qilamiz (masalan, tashqi API javob bermasa) — jim yo'qolmasin
process.on('unhandledRejection', (e) => console.error('unhandledRejection:', e));
