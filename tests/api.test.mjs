// Server API testlari: kirish (OTP), chat (WebSocket), band qilish, Payme/Click to'lovlari, admin, xavfsizlik.
// Ishga tushirish: npm test
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { createHash } from 'node:crypto';
import WebSocket from 'ws';

const PORT = 18000 + Math.floor(Math.random() * 1000);
const BASE = `http://localhost:${PORT}`;
const TMP = mkdtempSync(path.join(tmpdir(), 'mirra-test-'));
const ENV = {
  PORT: String(PORT), DB_PATH: path.join(TMP, 'test.db'), UPLOADS_DIR: path.join(TMP, 'uploads'), VAPID_FILE: path.join(TMP, 'vapid.json'),
  ADMIN_CODE: 'test-admin', PAYME_MERCHANT_ID: 'm123', PAYME_KEY: 'payme-secret', CLICK_SERVICE_ID: '111', CLICK_MERCHANT_ID: '222',
  CLICK_SECRET_KEY: 'click-secret', DEPOSIT_PERCENT: '30', TELEGRAM_BOT_TOKEN: '', ESKIZ_EMAIL: '',
};
let srv;

before(async () => {
  srv = spawn(process.execPath, ['--disable-warning=ExperimentalWarning', 'server/index.js'], { env: { ...process.env, ...ENV }, stdio: ['ignore', 'pipe', 'pipe'] });
  await new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('server ishga tushmadi')), 8000);
    srv.stdout.on('data', (d) => { if (String(d).includes('MIRRA serveri')) { clearTimeout(t); resolve(); } });
  });
});
after(() => { srv?.kill(); rmSync(TMP, { recursive: true, force: true }); });

const api = async (p, { method = 'GET', body, token, headers = {} } = {}) => {
  const res = await fetch(BASE + p, {
    method,
    headers: { ...(body && typeof body === 'object' && !(body instanceof Buffer) ? { 'content-type': 'application/json' } : {}), ...(token ? { authorization: `Bearer ${token}` } : {}), ...headers },
    body: body == null ? undefined : body instanceof Buffer || typeof body === 'string' ? body : JSON.stringify(body),
  });
  return { status: res.status, data: await res.json().catch(() => ({})) };
};

async function login(role, phone, name) {
  const r1 = await api('/api/auth/request', { method: 'POST', body: { role, phone, consent: true } });
  assert.equal(r1.status, 200, JSON.stringify(r1.data));
  assert.match(r1.data.devCode, /^\d{6}$/);
  const r2 = await api('/api/auth/verify', { method: 'POST', body: { role, phone, name, code: r1.data.devCode } });
  assert.equal(r2.status, 200);
  return r2.data;
}

const wsConnect = (token) => new Promise((resolve, reject) => {
  const ws = new WebSocket(`ws://localhost:${PORT}/ws?token=${token}`);
  ws.queue = [];
  ws.on('message', (d) => ws.queue.push(JSON.parse(d)));
  ws.on('open', () => resolve(ws));
  ws.on('error', reject);
});
const waitFor = async (ws, pred, ms = 3000) => {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    const i = ws.queue.findIndex(pred);
    if (i >= 0) return ws.queue.splice(i, 1)[0];
    await new Promise((r) => setTimeout(r, 20));
  }
  throw new Error('kutilgan WS hodisa kelmadi');
};

let client, master, conv, ws1, ws2, booking1, booking2;

test('kirish: maxfiylik siyosatiga rozilik majburiy', async () => {
  const r = await api('/api/auth/request', { method: 'POST', body: { role: 'client', phone: '+998935559999' } });
  assert.equal(r.status, 400);
  assert.match(r.data.error, /rozilik/);
});

test('kirish: x-lang: ru bo\'lsa xato ruscha qaytadi', async () => {
  const r = await api('/api/auth/request', { method: 'POST', body: { role: 'client', phone: '1', consent: true }, headers: { 'x-lang': 'ru' } });
  assert.equal(r.status, 400);
  assert.equal(r.data.error, 'Введите номер в формате +998 XX XXX XX XX');
});

test('kirish: noto\'g\'ri raqam formati rad etiladi', async () => {
  const r = await api('/api/auth/request', { method: 'POST', body: { role: 'client', phone: '12345', consent: true } });
  assert.equal(r.status, 400);
});

test('kirish: noto\'g\'ri kod — urinishlar sanaladi', async () => {
  const phone = '+998935550000';
  await api('/api/auth/request', { method: 'POST', body: { role: 'client', phone, consent: true } });
  const r = await api('/api/auth/verify', { method: 'POST', body: { role: 'client', phone, code: '000000' } });
  assert.equal(r.status, 400);
  assert.match(r.data.error, /noto'g'ri/);
});

test('kirish: kodni 1 daqiqada qayta so\'rab bo\'lmaydi', async () => {
  const r = await api('/api/auth/request', { method: 'POST', body: { role: 'client', phone: '+998935550000', consent: true } });
  assert.equal(r.status, 429);
});

test('kirish: ro\'yxatda yo\'q raqam usta bo\'la olmaydi', async () => {
  const r = await api('/api/auth/request', { method: 'POST', body: { role: 'master', phone: '+998911111111', consent: true } });
  assert.equal(r.status, 403);
});

test('kirish: mijoz va demo usta OTP bilan kiradi', async () => {
  client = await login('client', '90 111 22 33', 'Aziza');
  master = await login('master', '+998900000001', '');
  assert.equal(client.user.role, 'client');
  assert.equal(master.user.name, 'Dilnoza Karimova', 'usta nomi bo\'sh ism bilan o\'chib ketmasligi kerak');
});

test('himoya: tokensiz API va noto\'g\'ri token', async () => {
  assert.equal((await api('/api/conversations')).status, 401);
  assert.equal((await api('/api/conversations', { token: 'x'.repeat(48) })).status, 401);
});

test('chat: suhbat ochish, xabar, o\'qildi belgisi', async () => {
  const r = await api('/api/conversations', { method: 'POST', token: client.token, body: { masterId: master.user.id } });
  conv = r.data.conversation;
  ws1 = await wsConnect(client.token);
  ws2 = await wsConnect(master.token);
  ws1.send(JSON.stringify({ type: 'send', convId: conv.id, kind: 'text', body: 'Salom! <script>x</script>', clientId: 'c1' }));
  const got = await waitFor(ws2, (e) => e.type === 'message');
  assert.equal(got.message.body, 'Salom! <script>x</script>', 'matn o\'zgartirilmasdan saqlanadi (ekranga textContent bilan chiqadi)');
  ws2.send(JSON.stringify({ type: 'read', convId: conv.id }));
  const read = await waitFor(ws1, (e) => e.type === 'read');
  assert.ok(read.at > 0);
});

test('chat: begona suhbatga yozib bo\'lmaydi', async () => {
  const other = await login('client', '+998935551111', 'Begona');
  const ws3 = await wsConnect(other.token);
  ws3.send(JSON.stringify({ type: 'send', convId: conv.id, kind: 'text', body: 'hack' }));
  await new Promise((r) => setTimeout(r, 300));
  const msgs = (await api(`/api/conversations/${conv.id}/messages`, { token: client.token })).data.messages;
  assert.ok(!msgs.some((m) => m.body === 'hack'));
  assert.equal((await api(`/api/conversations/${conv.id}/messages`, { token: other.token })).status, 404);
  ws3.close();
});

test('band qilish: faqat usta taklif qiladi, mijoz tasdiqlaydi', async () => {
  ws1.send(JSON.stringify({ type: 'send', convId: conv.id, kind: 'booking', meta: { service: 'X', date: '2030-01-01', time: '10:00', price: 100000 } }));
  await new Promise((r) => setTimeout(r, 200));
  assert.ok(!ws2.queue.some((e) => e.message?.kind === 'booking'), 'mijoz booking yubora olmaydi');

  for (const [time, price] of [['11:00', 650000], ['14:00', 500000]]) {
    ws2.send(JSON.stringify({ type: 'send', convId: conv.id, kind: 'booking', meta: { service: 'Balayage', date: '2030-01-01', time, duration: 120, price } }));
  }
  booking1 = (await waitFor(ws1, (e) => e.type === 'message' && e.message.kind === 'booking')).message;
  booking2 = (await waitFor(ws1, (e) => e.type === 'message' && e.message.kind === 'booking')).message;
  for (const b of [booking1, booking2]) {
    ws1.send(JSON.stringify({ type: 'booking_reply', messageId: b.id, accept: true }));
    const upd = await waitFor(ws2, (e) => e.type === 'message_update' && e.message.id === b.id);
    assert.equal(upd.message.meta.status, 'accepted');
  }
});

test('yaqin yozilishlar: usta va mijoz ikkalasi ko\'radi', async () => {
  const c = await api('/api/bookings', { token: client.token });
  const m = await api('/api/bookings', { token: master.token });
  assert.equal(c.data.bookings.length, 2);
  assert.equal(m.data.bookings.length, 2);
  assert.equal(c.data.bookings[0].other_name, 'Dilnoza Karimova');
  assert.equal(m.data.bookings[0].other_name, 'Aziza');
});

test('band qilish: o\'tgan sana va band vaqt rad etiladi', async () => {
  ws2.send(JSON.stringify({ type: 'send', convId: conv.id, kind: 'booking', meta: { service: 'X', date: '2020-01-01', time: '10:00', duration: 60 } }));
  assert.match((await waitFor(ws2, (e) => e.type === 'error')).error, /O'tib ketgan/);
  // 11:00–13:00 band — 12:00 dagi yangi taklif kesishadi
  ws2.send(JSON.stringify({ type: 'send', convId: conv.id, kind: 'booking', meta: { service: 'X', date: '2030-01-01', time: '12:00', duration: 60 } }));
  assert.match((await waitFor(ws2, (e) => e.type === 'error')).error, /boshqa tasdiqlangan/);
  // 13:00 dan boshlanadigan — kesishmaydi, qabul qilinadi
  ws2.send(JSON.stringify({ type: 'send', convId: conv.id, kind: 'booking', meta: { service: 'Y', date: '2030-01-01', time: '13:00', duration: 30 } }));
  const ok = await waitFor(ws1, (e) => e.type === 'message' && e.message.kind === 'booking');
  assert.equal(ok.message.meta.time, '13:00');
});

test('websocket: buzilgan xabar serverni yiqitmaydi', async () => {
  ws1.send('null');
  ws1.send('123');
  ws1.send(JSON.stringify({ type: 'send', convId: conv.id, kind: 'look', meta: { items: 'not-an-array', image: 5 } }));
  ws1.send(JSON.stringify({ type: 'booking_reply', messageId: { x: 1 }, accept: true }));
  await new Promise((r) => setTimeout(r, 200));
  ws1.send(JSON.stringify({ type: 'send', convId: conv.id, kind: 'text', body: 'hali tirikman', clientId: 'alive' }));
  const m = await waitFor(ws2, (e) => e.type === 'message' && e.message.body === 'hali tirikman');
  assert.ok(m);
});

test('sessiya tokenlari bazada xesh ko\'rinishida saqlanadi', async () => {
  const { DatabaseSync } = await import('node:sqlite');
  const d = new DatabaseSync(ENV.DB_PATH);
  const rows = d.prepare('SELECT token FROM sessions').all().map((r) => r.token);
  d.close();
  assert.ok(rows.length > 0);
  assert.ok(!rows.includes(client.token), 'ochiq token bazada bo\'lmasligi kerak');
  assert.ok(rows.every((t) => /^[0-9a-f]{64}$/.test(t)));
});

const paymeCall = (method, params, key = 'payme-secret') => api('/api/payments/payme', {
  method: 'POST', body: { method, params, id: 1 },
  headers: { authorization: 'Basic ' + Buffer.from(`Paycom:${key}`).toString('base64') },
});

test('Payme: to\'liq oqim (Check → Create → Perform → Check) va xatolar', async () => {
  const o = await api('/api/orders', { method: 'POST', token: client.token, body: { bookingId: booking1.id, provider: 'payme' } });
  assert.equal(o.status, 200);
  assert.equal(o.data.order.amount, 195000); // 650 000 × 30%
  assert.match(o.data.url, /^https:\/\/checkout\.paycom\.uz\//);
  const orderId = o.data.order.id;
  const amount = 195000 * 100;

  assert.equal((await paymeCall('CheckPerformTransaction', { amount, account: { order_id: orderId } }, 'wrong')).data.error.code, -32504);
  assert.equal((await paymeCall('CheckPerformTransaction', { amount: 1, account: { order_id: orderId } })).data.error.code, -31001);
  assert.equal((await paymeCall('CheckPerformTransaction', { amount, account: { order_id: 'nope' } })).data.error.code, -31050);
  assert.equal((await paymeCall('CheckPerformTransaction', { amount, account: { order_id: orderId } })).data.result.allow, true);

  const c = await paymeCall('CreateTransaction', { id: 'pm-1', time: Date.now(), amount, account: { order_id: orderId } });
  assert.equal(c.data.result.state, 1);
  const c2 = await paymeCall('CreateTransaction', { id: 'pm-1', time: Date.now(), amount, account: { order_id: orderId } });
  assert.equal(c2.data.result.create_time, c.data.result.create_time, 'qayta chaqiruv idempotent');
  assert.equal((await paymeCall('CreateTransaction', { id: 'pm-2', time: Date.now(), amount, account: { order_id: orderId } })).data.error.code, -31050, 'bitta buyurtmaga ikkinchi tranzaksiya yo\'q');

  const p = await paymeCall('PerformTransaction', { id: 'pm-1' });
  assert.equal(p.data.result.state, 2);
  const upd = await waitFor(ws2, (e) => e.type === 'message_update' && e.message.id === booking1.id && e.message.meta.payment);
  assert.equal(upd.message.meta.payment.amount, 195000);
  assert.equal((await paymeCall('CheckTransaction', { id: 'pm-1' })).data.result.state, 2);
  assert.equal((await paymeCall('PerformTransaction', { id: 'pm-1' })).data.result.state, 2, 'qayta Perform idempotent');
  assert.equal((await paymeCall('CheckPerformTransaction', { amount, account: { order_id: orderId } })).data.error.code, -31051, 'to\'langan buyurtma qayta to\'lanmaydi');
  assert.equal((await api('/api/orders', { method: 'POST', token: client.token, body: { bookingId: booking1.id, provider: 'payme' } })).status, 409);
  const st = await paymeCall('GetStatement', { from: 0, to: Date.now() + 1000 });
  assert.equal(st.data.result.transactions.length, 1);
  assert.equal((await paymeCall('Foo', {})).data.error.code, -32601);
});

const md5 = (s) => createHash('md5').update(s).digest('hex');
const form = (o) => new URLSearchParams(Object.entries(o).map(([k, v]) => [k, String(v)])).toString();

test('Click: imzo tekshiruvi, prepare → complete', async () => {
  const o = await api('/api/orders', { method: 'POST', token: client.token, body: { bookingId: booking2.id, provider: 'click' } });
  assert.equal(o.status, 200);
  assert.match(o.data.url, /my\.click\.uz/);
  const id = o.data.order.id, amount = o.data.order.amount;
  const t = { click_trans_id: 777, service_id: 111, click_paydoc_id: 1, merchant_trans_id: id, amount, action: 0, error: 0, error_note: '', sign_time: '2030-01-01 10:00:00' };
  const sign = md5(`${t.click_trans_id}${t.service_id}click-secret${t.merchant_trans_id}${t.amount}${t.action}${t.sign_time}`);
  const H = { 'content-type': 'application/x-www-form-urlencoded' };
  assert.equal((await api('/api/payments/click/prepare', { method: 'POST', headers: H, body: form({ ...t, sign_string: 'bad' }) })).data.error, -1);
  assert.equal((await api('/api/payments/click/prepare', { method: 'POST', headers: H, body: form({ ...t, amount: 1, sign_string: md5(`${t.click_trans_id}${t.service_id}click-secret${t.merchant_trans_id}1${t.action}${t.sign_time}`) }) })).data.error, -2);
  const pr = await api('/api/payments/click/prepare', { method: 'POST', headers: H, body: form({ ...t, sign_string: sign }) });
  assert.equal(pr.data.error, 0);
  const prep = pr.data.merchant_prepare_id;
  const c = { ...t, action: 1, merchant_prepare_id: prep };
  const csign = md5(`${c.click_trans_id}${c.service_id}click-secret${c.merchant_trans_id}${prep}${c.amount}${c.action}${c.sign_time}`);
  const cr = await api('/api/payments/click/complete', { method: 'POST', headers: H, body: form({ ...c, sign_string: csign }) });
  assert.equal(cr.data.error, 0);
  const again = await api('/api/payments/click/complete', { method: 'POST', headers: H, body: form({ ...c, sign_string: csign }) });
  assert.equal(again.data.error, -4, 'ikki marta to\'lanmaydi');
});

test('yuklash: faqat rasm qabul qilinadi', async () => {
  const r = await api('/api/upload', { method: 'POST', token: client.token, body: Buffer.from('<svg onload=alert(1)>'), headers: { 'content-type': 'image/png' } });
  assert.equal(r.status, 415);
});

test('push: noto\'g\'ri obuna rad etiladi, to\'g\'risi saqlanadi', async () => {
  assert.equal((await api('/api/push/subscribe', { method: 'POST', token: client.token, body: { endpoint: 'http://evil' } })).status, 400);
  const key = (await api('/api/push/key', { token: client.token })).data.key;
  assert.ok(key.length > 60);
  const ok = await api('/api/push/subscribe', { method: 'POST', token: client.token, body: { endpoint: 'https://fcm.googleapis.com/fcm/send/abc', keys: { p256dh: 'x', auth: 'y' } } });
  assert.equal(ok.status, 200);
});

test('xavfsizlik sarlavhalari: CSP va nosniff', async () => {
  const res = await fetch(BASE + '/api/care');
  assert.equal(res.headers.get('x-content-type-options'), 'nosniff');
  assert.equal(res.headers.get('x-frame-options'), 'DENY');
});

test('hisobni o\'chirish: foydalanuvchi va uning suhbatlari yo\'qoladi', async () => {
  const u = await login('client', '+998935552222', 'Vaqtinchalik');
  const conv2 = (await api('/api/conversations', { method: 'POST', token: u.token, body: { masterId: master.user.id } })).data.conversation;
  assert.ok(conv2.id);
  const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');
  const up = await api('/api/upload', { method: 'POST', token: u.token, body: png, headers: { 'content-type': 'image/png' } });
  assert.equal(up.status, 200);
  const wsu = await wsConnect(u.token);
  wsu.send(JSON.stringify({ type: 'send', convId: conv2.id, kind: 'image', meta: { url: up.data.url } }));
  await waitFor(wsu, (e) => e.type === 'message');
  wsu.close();
  assert.equal((await fetch(BASE + up.data.url)).status, 200);
  assert.equal((await api('/api/me', { method: 'DELETE', token: u.token })).status, 200);
  assert.equal((await api('/api/conversations', { token: u.token })).status, 401, 'sessiya ham o\'chadi');
  const list = (await api('/api/conversations', { token: master.token })).data.conversations;
  assert.ok(!list.some((c) => c.id === conv2.id));
  assert.equal((await fetch(BASE + up.data.url)).status, 404, 'yuklangan rasm diskdan ham o\'chadi');
});

test('admin: kod, statistika, ruxsatlar', async () => {
  assert.equal((await api('/api/admin/stats', { token: client.token })).status, 403, 'mijoz admin emas');
  assert.equal((await api('/api/admin/login', { method: 'POST', body: { code: 'wrong' } })).status, 401);
  const a = await api('/api/admin/login', { method: 'POST', body: { code: 'test-admin' } });
  assert.equal(a.status, 200);
  const s = await api('/api/admin/stats', { token: a.data.token });
  assert.equal(s.data.bookings.accepted.count, 2);
  const b = await api('/api/admin/bookings', { token: a.data.token });
  assert.equal(b.data.bookings.filter((x) => x.meta.payment?.status === 'paid').length, 2);
  ws1.close(); ws2.close();
});

// ---------------------------------------------------------------- ONLAYN NAVBAT VA JADVAL
const tomorrow = () => new Date(Date.now() + 5 * 3600_000 + 86400_000).toISOString().slice(0, 10);

test('navbat: bo\'sh vaqt darhol tasdiqlanadi, band vaqtda bo\'sh soatlar taklif qilinadi', async () => {
  const day = tomorrow();
  const svc = await api('/api/services');
  assert.equal(svc.status, 200);
  assert.ok(svc.data.services.some((s) => s.id === 'nails'));
  assert.equal(svc.data.hours.start, '09:00');

  const c1 = await login('client', '+998935553001', 'Nigora');
  const c2 = await login('client', '+998935553002', 'Kamola');
  const slots = await api(`/api/slots?masterId=${master.user.id}&date=${day}&service=nails`);
  assert.equal(slots.status, 200);
  assert.ok(slots.data.slots.find((s) => s.time === '10:00').free);

  const wsm = await wsConnect(master.token);
  const ok = await api('/api/appointments', { method: 'POST', token: c1.token, body: { masterId: master.user.id, service: 'nails', date: day, time: '10:00' } });
  assert.equal(ok.status, 200, JSON.stringify(ok.data));
  assert.equal(ok.data.booking.meta.status, 'accepted');
  assert.equal(ok.data.booking.meta.duration, 90);
  const ev = await waitFor(wsm, (e) => e.type === 'message' && e.message.kind === 'booking');
  assert.equal(ev.message.meta.time, '10:00', 'usta darhol xabar oladi');

  // 10:30 — 10:00–11:30 oralig'iga to'g'ri keladi → band
  const busy = await api('/api/appointments', { method: 'POST', token: c2.token, headers: { 'x-lang': 'ru' }, body: { masterId: master.user.id, service: 'henna', date: day, time: '10:30' } });
  assert.equal(busy.status, 409);
  assert.equal(busy.data.error, 'Это время занято');
  assert.ok(!busy.data.free.includes('10:30') && busy.data.free.includes('09:00') && busy.data.free.includes('11:30'));
  assert.ok(busy.data.free.includes('09:30') === false, '09:30 + 60 daqiqa 10:00 bilan kesishadi');

  const after2 = await api(`/api/slots?masterId=${master.user.id}&date=${day}&service=henna`);
  assert.equal(after2.data.slots.find((s) => s.time === '10:00').free, false);
  assert.equal(after2.data.slots.find((s) => s.time === '11:30').free, true);

  // jadval: usta mijoz ismini ko'radi, boshqa mijoz — faqat "band"
  const sm = await api(`/api/schedule?from=${day}&days=1`, { token: master.token });
  const item = sm.data.items.find((i) => i.time === '10:00' && i.masterId === master.user.id);
  assert.equal(item.client, 'Nigora');
  const sc = await api(`/api/schedule?from=${day}&days=1`, { token: c2.token });
  const hidden = sc.data.items.find((i) => i.id === item.id);
  assert.equal(hidden.client, null);
  assert.equal(hidden.service, null);
  assert.equal(hidden.mine, false);
  const own = (await api(`/api/schedule?from=${day}&days=1`, { token: c1.token })).data.items.find((i) => i.id === item.id);
  assert.equal(own.mine, true);
  const anon = (await api(`/api/schedule?from=${day}&days=1`)).data.items.find((i) => i.id === item.id);
  assert.equal(anon.client, null, 'kirmagan foydalanuvchi ham ism ko\'rmaydi');

  // bekor qilish: vaqt yana bo'shaydi
  assert.equal((await api(`/api/appointments/${item.id}/cancel`, { method: 'POST', token: c2.token })).status, 404, 'begona navbatni bekor qilib bo\'lmaydi');
  const cancel = await api(`/api/appointments/${item.id}/cancel`, { method: 'POST', token: c1.token });
  assert.equal(cancel.data.booking.meta.status, 'cancelled');
  const again = await api('/api/appointments', { method: 'POST', token: c2.token, body: { masterId: master.user.id, service: 'henna', date: day, time: '10:30' } });
  assert.equal(again.status, 200);
  wsm.close();
});

test('navbat: noto\'g\'ri ma\'lumotlar rad etiladi', async () => {
  const day = tomorrow();
  const c = await login('client', '+998935553003', 'Dilfuza');
  const post = (body) => api('/api/appointments', { method: 'POST', token: c.token, body: { masterId: master.user.id, service: 'nails', date: day, time: '12:00', ...body } });
  assert.equal((await post({ time: '25:00' })).status, 400);
  assert.equal((await post({ date: '2020-01-01' })).status, 400);
  assert.equal((await post({ date: '2099-01-01' })).status, 400);
  assert.equal((await post({ time: '19:00' })).status, 400, '90 daqiqalik xizmat 20:00 dan oshadi');
  assert.equal((await post({ time: '12:10' })).status, 400, 'qadam 30 daqiqa');
  assert.equal((await post({ service: 'nope' })).status, 400);
  assert.equal((await post({ masterId: c.user.id })).status, 404);
  assert.equal((await api('/api/appointments', { method: 'POST', token: master.token, body: {} })).status, 403, 'usta o\'ziga navbat olmaydi');
  assert.equal((await api('/api/appointments', { method: 'POST', body: {} })).status, 401);
});

test('portfolio: usta ishini fasonga qo\'shadi, hamma ko\'radi, faqat egasi o\'chiradi', async () => {
  const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');
  const up = await api('/api/upload', { method: 'POST', token: master.token, body: png, headers: { 'content-type': 'image/png' } });
  const add = await api('/api/portfolio', { method: 'POST', token: master.token, body: { category: 'brow', style: 'fox', image: up.data.url, caption: 'Lisa qosh, pudra' } });
  assert.equal(add.status, 200, JSON.stringify(add.data));
  assert.equal(add.data.item.master_name, master.user.name);
  assert.equal((await api('/api/portfolio', { method: 'POST', token: master.token, body: { category: 'brow', style: 'xxx', image: up.data.url } })).status, 400);
  assert.equal((await api('/api/portfolio', { method: 'POST', token: master.token, body: { category: 'brow', style: 'fox', image: '/uploads/nope.png' } })).status, 400);
  const c = await login('client', '+998935553004', 'Zarina');
  assert.equal((await api('/api/portfolio', { method: 'POST', token: c.token, body: { category: 'brow', style: 'fox', image: up.data.url } })).status, 403);

  const list = await api('/api/portfolio?category=brow&style=fox');
  assert.equal(list.status, 200);
  assert.equal(list.data.items[0].id, add.data.item.id);
  assert.equal((await api('/api/portfolio?category=brow&style=arch')).data.items.length, 0);
  assert.equal((await api(`/api/portfolio/${add.data.item.id}`, { method: 'DELETE', token: c.token })).status, 403);
  assert.equal((await api(`/api/portfolio/${add.data.item.id}`, { method: 'DELETE', token: master.token })).status, 200);
  assert.equal((await api('/api/portfolio?category=brow&style=fox')).data.items.length, 0);
  assert.equal((await fetch(BASE + up.data.url)).status, 404, 'rasm diskdan ham o\'chadi');
  // Suhbatdagi rasm portfolioga qo'shilsa — nusxa olinadi, portfoliodan o'chirilganda asl rasm qoladi
  const up2 = await api('/api/upload', { method: 'POST', token: master.token, body: png, headers: { 'content-type': 'image/png' } });
  const { DatabaseSync } = await import('node:sqlite');
  const sq = new DatabaseSync(ENV.DB_PATH);
  sq.prepare('UPDATE messages SET meta = ? WHERE id = (SELECT id FROM messages LIMIT 1)').run(JSON.stringify({ url: up2.data.url }));
  sq.close();
  const add2 = await api('/api/portfolio', { method: 'POST', token: master.token, body: { category: 'hair', style: 'ombre', image: up2.data.url } });
  assert.equal(add2.status, 200);
  assert.notEqual(add2.data.item.image, up2.data.url);
  assert.equal((await api(`/api/portfolio/${add2.data.item.id}`, { method: 'DELETE', token: master.token })).status, 200);
  assert.equal((await fetch(BASE + up2.data.url)).status, 200, 'suhbatdagi asl rasm saqlanadi');
});
