// Telegram bot: to'liq kirish oqimi va bildirishnomalar — soxta Telegram serveri bilan.
// Haqiqiy token kerak emas: bot TELEGRAM_API_BASE orqali mahalliy mock serverga ulanadi.
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import WebSocket from 'ws';

const APP = 19000 + Math.floor(Math.random() * 500);
const MOCK = APP + 600;
const BASE = `http://localhost:${APP}`;
const TMP = mkdtempSync(path.join(tmpdir(), 'mirra-tg-'));

// ---------------------------------------------------------------- soxta Telegram
const queue = [];      // bot oladigan update'lar
const sent = [];       // bot yuborgan xabarlar
let updateId = 1;
const mock = http.createServer((req, res) => {
  let body = '';
  req.on('data', (c) => (body += c));
  req.on('end', () => {
    const data = body ? JSON.parse(body) : {};
    const method = req.url.split('/').pop();
    const ok = (result) => { res.writeHead(200, { 'content-type': 'application/json' }); res.end(JSON.stringify({ ok: true, result })); };
    if (!req.url.startsWith('/bottest-token/')) { res.writeHead(401); res.end(JSON.stringify({ ok: false, description: 'Unauthorized' })); return; }
    if (method === 'getUpdates') {
      const send = () => ok(queue.splice(0).filter((u) => u.update_id >= (data.offset ?? 0)));
      if (queue.length) send(); else setTimeout(send, 150);
      return;
    }
    if (method === 'sendMessage') { sent.push(data); ok({ message_id: sent.length }); return; }
    ok(true);
  });
});
const push = (message) => queue.push({ update_id: updateId++, message });
const waitSent = async (pred, ms = 4000) => {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    const m = sent.find(pred);
    if (m) return m;
    await new Promise((r) => setTimeout(r, 30));
  }
  throw new Error('bot kutilgan xabarni yubormadi');
};

let srv;
before(async () => {
  await new Promise((r) => mock.listen(MOCK, r));
  srv = spawn(process.execPath, ['--disable-warning=ExperimentalWarning', 'server/index.js'], {
    env: {
      ...process.env, PORT: String(APP), DB_PATH: path.join(TMP, 'tg.db'), UPLOADS_DIR: path.join(TMP, 'up'), VAPID_FILE: path.join(TMP, 'v.json'),
      TELEGRAM_BOT_TOKEN: 'test-token', TELEGRAM_BOT_USERNAME: 'mirra_test_bot', TELEGRAM_API_BASE: `http://localhost:${MOCK}`,
      PUBLIC_URL: 'https://mirra.example', ESKIZ_EMAIL: '', NODE_ENV: 'production', DEMO_MODE: '',
    },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  await new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('server ishga tushmadi')), 8000);
    srv.stdout.on('data', (d) => { if (String(d).includes('MIRRA serveri')) { clearTimeout(t); resolve(); } });
  });
});
after(() => { srv?.kill(); mock.close(); rmSync(TMP, { recursive: true, force: true }); });

const api = async (p, opts = {}) => {
  const res = await fetch(BASE + p, { ...opts, headers: { 'content-type': 'application/json', ...opts.headers } });
  return { status: res.status, data: await res.json().catch(() => ({})) };
};

let client;

test('productionda (demo o\'chiq) faqat Telegram usuli yoqiladi', async () => {
  const m = (await api('/api/auth/methods')).data;
  assert.equal(m.telegram, true);
  assert.equal(m.bot, 'mirra_test_bot');
  assert.equal(m.sms, false, 'SMS ulanmagan va demo o\'chiq — kod ekranda ko\'rsatilmaydi');
  assert.equal((await api('/api/auth/request', { method: 'POST', body: JSON.stringify({ role: 'client', phone: '+998901112299', consent: true }) })).status, 503);
});

test('Telegram orqali kirish: /start → raqam ulashish → sayt avtomatik kiradi', async () => {
  const start = await api('/api/auth/telegram/start', { method: 'POST', body: JSON.stringify({ role: 'client', name: 'Zarina', consent: true }) });
  assert.equal(start.status, 200);
  assert.match(start.data.url, /^https:\/\/t\.me\/mirra_test_bot\?start=[0-9a-f]{24}$/);
  const nonce = start.data.nonce;

  push({ chat: { id: 111 }, from: { id: 111, language_code: 'ru' }, text: `/start ${nonce}` });
  const welcome = await waitSent((m) => m.chat_id === 111 && m.reply_markup?.keyboard);
  assert.match(welcome.text, /Добро пожаловать/, 'ruscha Telegram foydalanuvchiga ruscha javob');
  assert.equal(welcome.reply_markup.keyboard[0][0].request_contact, true);

  assert.equal((await api(`/api/auth/telegram/poll?nonce=${nonce}`)).status, 202, 'tasdiqlanmaguncha kutadi');

  // Boshqa odamning kontakti — rad etiladi
  push({ chat: { id: 111 }, from: { id: 111 }, contact: { phone_number: '998907770000', user_id: 999 } });
  await waitSent((m) => m.chat_id === 111 && /своим|o'z/.test(m.text));
  assert.equal((await api(`/api/auth/telegram/poll?nonce=${nonce}`)).status, 202);

  // O'z kontakti
  push({ chat: { id: 111 }, from: { id: 111, language_code: 'ru' }, contact: { phone_number: '998901112299', user_id: 111 } });
  await waitSent((m) => m.chat_id === 111 && /подтверждён/.test(m.text));
  const done = await api(`/api/auth/telegram/poll?nonce=${nonce}`);
  assert.equal(done.status, 200);
  assert.equal(done.data.user.phone, '+998901112299');
  assert.equal(done.data.user.name, 'Zarina');
  client = done.data;
  assert.equal((await api(`/api/auth/telegram/poll?nonce=${nonce}`)).status, 410, 'havola bir martalik');
});

test('ro\'yxatda yo\'q raqam Telegram orqali ham usta bo\'la olmaydi', async () => {
  const start = await api('/api/auth/telegram/start', { method: 'POST', body: JSON.stringify({ role: 'master', name: 'X', consent: true }) });
  push({ chat: { id: 222 }, from: { id: 222 }, text: `/start ${start.data.nonce}` });
  await waitSent((m) => m.chat_id === 222 && m.reply_markup?.keyboard);
  push({ chat: { id: 222 }, from: { id: 222 }, contact: { phone_number: '998935554433', user_id: 222 } });
  const msg = await waitSent((m) => m.chat_id === 222 && !m.reply_markup?.keyboard);
  assert.match(msg.text, /ustalar ro'yxatida yo'q/, 'bot "tasdiqlandi" demasdan, aniq sababni aytadi');
  const r = await api(`/api/auth/telegram/poll?nonce=${start.data.nonce}`);
  assert.equal(r.status, 403);
});

test('oflayn foydalanuvchiga yangi xabar Telegram orqali yetkaziladi', async () => {
  // Demo usta Telegram orqali kiradi (chat 333), keyin oflayn bo'ladi
  const st = await api('/api/auth/telegram/start', { method: 'POST', body: JSON.stringify({ role: 'master', name: '', consent: true }) });
  push({ chat: { id: 333 }, from: { id: 333 }, text: `/start ${st.data.nonce}` });
  await waitSent((m) => m.chat_id === 333 && m.reply_markup?.keyboard);
  push({ chat: { id: 333 }, from: { id: 333 }, contact: { phone_number: '998900000001', user_id: 333 } });
  await waitSent((m) => m.chat_id === 333 && /tasdiqlandi/.test(m.text));
  const master = (await api(`/api/auth/telegram/poll?nonce=${st.data.nonce}`)).data;
  assert.equal(master.user.name, 'Dilnoza Karimova');

  const conv = (await api('/api/conversations', { method: 'POST', body: JSON.stringify({ masterId: master.user.id }), headers: { authorization: `Bearer ${client.token}` } })).data.conversation;
  const ws = await new Promise((res, rej) => { const w = new WebSocket(`ws://localhost:${APP}/ws?token=${client.token}`); w.on('open', () => res(w)); w.on('error', rej); });
  ws.send(JSON.stringify({ type: 'send', convId: conv.id, kind: 'text', body: 'Salom, shanbaga yozilsam bo\'ladimi?' }));
  const note = await waitSent((m) => m.chat_id === '333' || m.chat_id === 333 ? /💬/.test(m.text) : false);
  assert.match(note.text, /Zarina/);
  assert.match(note.text, /shanbaga/);
  assert.match(note.text, /https:\/\/mirra\.example\/#chat/);
  ws.close();
});
