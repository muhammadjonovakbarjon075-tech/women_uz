// MIRRA ADMIN PANEL: statistika, ustalar, mijozlar, band qilishlar, parvarish videolari.
const $ = (s) => document.querySelector(s);
const el = (tag, cls, text) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
};
import { fmtNum, fmtSum, compact, fmtDate as fmtD, fmtShortDay } from './format.js';
import { t, getLang, applyI18n, onLangChange, mountLangSwitch } from './i18n.js';

applyI18n();
document.querySelectorAll('.lang-switch').forEach(mountLangSwitch);
const fmtDate = (ts) => fmtD(ts, { year: true, short: true });
const STATUS = (st) => t(`adm.st.${st}`);

let token = null;
try { token = sessionStorage.getItem('mirra.admin'); } catch {}

let toastT;
function toast(m) {
  const box = $('#toast');
  box.textContent = m;
  box.classList.add('on');
  clearTimeout(toastT);
  toastT = setTimeout(() => box.classList.remove('on'), 2200);
}

async function api(path, opts = {}) {
  let res;
  try {
    res = await fetch(path, {
      ...opts,
      headers: { 'content-type': 'application/json', 'x-lang': getLang(), ...(token ? { authorization: `Bearer ${token}` } : {}) },
    });
  } catch { throw new Error(t('err.offline')); }
  const data = await res.json().catch(() => ({}));
  if (res.status === 403 || res.status === 401) {
    if (path !== '/api/admin/login') logout();
    throw new Error(data.error && !/^[a-z_]+$/.test(data.error) ? data.error : t('adm.noAccess'));
  }
  if (!res.ok) throw new Error(data.error && !/^[a-z_]+$/.test(data.error) ? data.error : t('pf.failed'));
  return data;
}

// ---------------------------------------------------------------- kirish
$('#adminLoginForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  $('#adminError').textContent = '';
  try {
    const r = await api('/api/admin/login', { method: 'POST', body: JSON.stringify({ code: $('#adminCode').value }) });
    token = r.token;
    try { sessionStorage.setItem('mirra.admin', token); } catch {}
    start();
  } catch (err) { $('#adminError').textContent = err.message; }
});
$('#adminLogout').addEventListener('click', logout);
function logout() {
  token = null;
  try { sessionStorage.removeItem('mirra.admin'); } catch {}
  $('#adminApp').hidden = true;
  $('#adminLogin').hidden = false;
}

function start() {
  $('#adminLogin').hidden = true;
  $('#adminApp').hidden = false;
  show('dash');
}

// ---------------------------------------------------------------- navigatsiya
const loaders = { dash: loadDash, masters: () => loadUsers('master'), clients: () => loadUsers('client'), bookings: loadBookings, care: loadCare };
function show(sec) {
  document.querySelectorAll('#adminNav button').forEach((b) => (b.dataset.sec === sec ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current')));
  document.querySelectorAll('.a-main section').forEach((s) => (s.hidden = s.dataset.sec !== sec));
  loaders[sec]().catch((e) => toast(e.message));
}
document.querySelectorAll('#adminNav button').forEach((b) => b.addEventListener('click', () => show(b.dataset.sec)));
$('#refreshBtn').addEventListener('click', () => loadDash().catch((e) => toast(e.message)));

document.querySelectorAll('dialog').forEach((d) => d.addEventListener('click', (e) => {
  if (e.target === d || e.target.closest('[data-close]')) d.close();
}));

function confirmAction(text) {
  return new Promise((resolve) => {
    const d = $('#confirmDialog');
    $('#confirmText').textContent = text;
    const yes = $('#confirmYes');
    const done = (v) => { yes.onclick = null; d.onclose = null; if (d.open) d.close(); resolve(v); };
    yes.onclick = () => done(true);
    d.onclose = () => done(false);
    d.showModal();
  });
}

// ---------------------------------------------------------------- dashboard
async function loadDash() {
  const s = await api('/api/admin/stats');
  const k = $('#kpis');
  k.innerHTML = '';
  const accepted = s.bookings.accepted ?? { count: 0, sum: 0 };
  [
    [t('adm.kpi.clients'), s.clients, t('adm.kpi.online', { n: s.online })],
    [t('adm.kpi.masters'), s.masters, ''],
    [t('adm.kpi.convs'), s.conversations, ''],
    [t('adm.kpi.msgs'), s.messages24h, t('adm.kpi.total', { n: fmtNum(s.messages) })],
    [t('adm.kpi.looks'), s.looks, t('adm.kpi.looksSub')],
    [t('adm.kpi.bookings'), accepted.count, fmtSum(accepted.sum), true],
  ].forEach(([label, v, sub, accent], i) => {
    const c = el('div', `kpi rise${accent ? ' accent' : ''}`);
    c.style.setProperty('--i', i);
    c.append(el('small', '', label), el('b', '', fmtNum(v)));
    if (sub) c.append(el('span', '', sub));
    k.append(c);
  });

  // 14 kunlik grafik — bo'sh kunlar 0 bilan
  const chart = $('#chart');
  chart.innerHTML = '';
  const map = Object.fromEntries(s.daily.map((d) => [d.d, d.n]));
  const days = [];
  for (let i = 13; i >= 0; i--) {
    const d = new Date(); d.setDate(d.getDate() - i);
    const key = d.toLocaleDateString('en-CA');
    days.push({ key, label: fmtShortDay(d), n: map[key] ?? 0 });
  }
  const max = Math.max(1, ...days.map((d) => d.n));
  if (!days.some((d) => d.n)) chart.append(el('p', 'chart-empty', t('adm.noMessages')));
  else days.forEach((d, i) => {
    const b = el('div', 'bar');
    const bar = el('i');
    bar.style.height = `${Math.max(2, (d.n / max) * 85)}%`;
    bar.style.setProperty('--i', i);
    bar.dataset.v = d.n ? String(d.n) : '';
    b.title = t('adm.msgsDay', { d: d.label, n: d.n });
    b.append(bar, el('small', '', d.label));
    chart.append(b);
  });

  const bs = $('#bookingSummary');
  bs.innerHTML = '';
  const total = Object.values(s.bookings).reduce((a, b) => a + b.count, 0);
  const colors = { pending: '#e6c983', accepted: '#5cc08e', declined: '#e39a9a' };
  for (const st of ['pending', 'accepted', 'declined']) {
    const v = s.bookings[st]?.count ?? 0;
    const row = el('div', 'bk-row');
    const track = el('div', 'track');
    const fill = el('i');
    fill.style.width = `${total ? (v / total) * 100 : 0}%`;
    fill.style.background = colors[st];
    track.append(fill);
    row.append(el('span', '', STATUS(st)), el('b', '', String(v)), track);
    bs.append(row);
  }
  const tot = el('div', 'bk-total');
  tot.append(el('span', '', t('adm.revenue')), el('b', '', fmtSum(accepted.sum)));
  bs.append(tot);
}

// ---------------------------------------------------------------- foydalanuvchilar
async function loadUsers(role) {
  const { users } = await api(`/api/admin/users?role=${role}`);
  const tbl = role === 'master' ? $('#mastersTable') : $('#clientsTable');
  tbl.innerHTML = '';
  const head = el('thead');
  const hr = el('tr');
  (role === 'master' ? ['master', 'spec', 'phone', 'rating', 'convs', 'added', ''] : ['client', 'phone', 'convs', 'registered', ''])
    .forEach((h) => hr.append(el('th', '', h ? t(`adm.col.${h}`) : '')));
  head.append(hr);
  const body = el('tbody');
  if (!users.length) {
    const tr = el('tr', 'empty-row');
    const td = el('td', '', t(role === 'master' ? 'adm.noMasters' : 'adm.noClients'));
    td.colSpan = 7;
    tr.append(td);
    body.append(tr);
  }
  users.forEach((u, i) => {
    const tr = el('tr');
    tr.style.setProperty('--i', i);
    const name = el('td');
    if (u.online) name.append(el('span', 'dot-online'));
    name.append(el('b', '', u.name));
    if (u.is_demo) name.append(el('span', 'tag-demo', 'DEMO'));
    const actions = el('td', 'actions');
    if (role === 'master') {
      const edit = el('button', 'icon-btn', '✎');
      edit.title = t('adm.edit');
      edit.setAttribute('aria-label', `${u.name} — ${t('adm.edit')}`);
      edit.onclick = () => openMaster(u);
      actions.append(edit);
    }
    const del = el('button', 'icon-btn', '🗑');
    del.title = t('adm.delete');
    del.setAttribute('aria-label', `${u.name} — ${t('adm.delete')}`);
    del.onclick = async () => {
      if (!(await confirmAction(t('adm.deleteUser', { name: u.name })))) return;
      try { await api(`/api/admin/users/${u.id}`, { method: 'DELETE' }); toast(t('adm.deleted')); loadUsers(role); } catch (e) { toast(e.message); }
    };
    actions.append(del);
    if (role === 'master') {
      tr.append(name, el('td', '', u.specialty ?? '—'), el('td', '', u.phone), el('td', 'num', u.rating != null ? `★ ${u.rating.toFixed(1)}` : '—'),
        el('td', 'num', String(u.convs)), el('td', '', fmtDate(u.created_at)), actions);
    } else {
      tr.append(name, el('td', '', u.phone), el('td', 'num', String(u.convs)), el('td', '', fmtDate(u.created_at)), actions);
    }
    body.append(tr);
  });
  tbl.append(head, body);
}

$('#addMasterBtn').addEventListener('click', () => openMaster(null));
function openMaster(u) {
  $('#masterDialogTitle').dataset.i18n = u ? 'adm.masterEdit' : 'adm.masterAdd';
  $('#masterDialogTitle').textContent = t($('#masterDialogTitle').dataset.i18n);
  $('#mId').value = u?.id ?? '';
  $('#mName').value = u?.name ?? '';
  $('#mPhone').value = u?.phone ?? '';
  $('#mPhoneField').hidden = !!u;
  $('#mPhone').required = !u;
  $('#mSpec').value = u?.specialty ?? '';
  $('#mBio').value = '';
  $('#mRating').value = u?.rating ?? '';
  $('#masterError').textContent = '';
  $('#masterDialog').showModal();
}
$('#masterForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const id = $('#mId').value;
  const payload = { name: $('#mName').value, specialty: $('#mSpec').value, bio: $('#mBio').value, rating: $('#mRating').value === '' ? null : Number($('#mRating').value) };
  try {
    if (id) await api(`/api/admin/users/${id}`, { method: 'PATCH', body: JSON.stringify(payload) });
    else await api('/api/admin/masters', { method: 'POST', body: JSON.stringify({ ...payload, phone: $('#mPhone').value }) });
    $('#masterDialog').close();
    toast(t('adm.saved'));
    loadUsers('master');
  } catch (err) { $('#masterError').textContent = err.message; }
});

// ---------------------------------------------------------------- band qilishlar
let bookings = [];
let bkFilter = 'all';
$('#bkFilter').addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  bkFilter = b.dataset.v;
  $('#bkFilter').querySelectorAll('button').forEach((x) => x.setAttribute('aria-checked', String(x === b)));
  renderBookings();
});
async function loadBookings() {
  ({ bookings } = await api('/api/admin/bookings'));
  renderBookings();
}
function renderBookings() {
  const tbl = $('#bookingsTable');
  tbl.innerHTML = '';
  const head = el('thead');
  const hr = el('tr');
  ['when', 'service', 'client', 'master', 'price', 'deposit', 'status'].forEach((h) => hr.append(el('th', '', t(`adm.col.${h}`))));
  head.append(hr);
  const body = el('tbody');
  const list = bookings.filter((b) => bkFilter === 'all' || b.meta.status === bkFilter);
  if (!list.length) {
    const tr = el('tr', 'empty-row');
    const td = el('td', '', t('adm.noBookings'));
    td.colSpan = 7;
    tr.append(td);
    body.append(tr);
  }
  list.forEach((b, i) => {
    const tr = el('tr');
    tr.style.setProperty('--i', i);
    const when = `${fmtD(new Date(`${b.meta.date}T${b.meta.time}`), { short: true })} · ${b.meta.time}`;
    const st = el('td');
    st.append(el('span', `status ${b.meta.status}`, STATUS(b.meta.status)));
    tr.append(el('td', '', when), el('td', '', b.meta.service), el('td', '', b.client), el('td', '', b.master),
      el('td', 'num', b.meta.price ? fmtSum(b.meta.price) : '—'),
      el('td', 'num', b.meta.payment?.status === 'paid' ? `✓ ${fmtSum(b.meta.payment.amount)}` : '—'), st);
    body.append(tr);
  });
  tbl.append(head, body);
}

// ---------------------------------------------------------------- parvarish videolari
let careTopics = {};
async function loadCare() {
  const r = await api('/api/admin/care');
  careTopics = r.topics;
  $('#ytState').textContent = t(r.youtube ? 'adm.ytOn' : 'adm.ytOff');
  $('#syncBtn').disabled = !r.youtube;
  const sel = $('#videoTopic');
  sel.innerHTML = '';
  Object.keys(careTopics).forEach((k) => sel.append(new Option(t(`topic.${k}`), k)));
  const box = $('#careAdmin');
  box.innerHTML = '';
  for (const k of Object.keys(careTopics)) {
    const card = el('div', 'a-card');
    card.append(el('h3', '', t(`topic.${k}`)));
    const vids = r.videos.filter((v) => v.topic === k).sort((a, b) => b.pinned - a.pinned || b.score - a.score);
    if (!vids.length) card.append(el('p', 'hint', t('adm.noVideos')));
    for (const v of vids) {
      const row = el('div', 'v-row');
      const img = el('img');
      img.src = `https://i.ytimg.com/vi/${encodeURIComponent(v.youtube_id)}/mqdefault.jpg`;
      img.alt = '';
      img.loading = 'lazy';
      const info = el('div');
      const title = el('b', '', v.title);
      info.append(title);
      const meta = el('small', '', `${v.channel ?? ''} · 👁 ${compact(v.views)} · ♥ ${compact(v.likes)}${v.views && v.likes != null ? ` · ${((v.likes / v.views) * 100).toFixed(1)}%` : ''}`);
      meta.append(el('span', 'v-src', t(v.source === 'api' ? 'adm.src.api' : 'adm.src.manual')));
      info.append(meta);
      const act = el('div', 'actions');
      const pin = el('button', 'icon-btn', v.pinned ? '★' : '☆');
      pin.title = t(v.pinned ? 'adm.unpin' : 'adm.pin');
      pin.setAttribute('aria-label', pin.title);
      pin.onclick = async () => { await api(`/api/admin/care/${v.id}`, { method: 'PATCH', body: JSON.stringify({ pinned: !v.pinned }) }); loadCare(); };
      const del = el('button', 'icon-btn', '🗑');
      del.setAttribute('aria-label', t('adm.delete'));
      del.onclick = async () => { await api(`/api/admin/care/${v.id}`, { method: 'DELETE' }); toast(t('adm.deleted')); loadCare(); };
      act.append(pin, del);
      row.append(img, info, act);
      card.append(row);
    }
    box.append(card);
  }
}
$('#addVideoForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    const r = await api('/api/admin/care', { method: 'POST', body: JSON.stringify({ url: $('#videoUrl').value, topic: $('#videoTopic').value, title: $('#videoTitle').value }) });
    toast(t(r.withStats ? 'adm.addedStats' : 'adm.added'));
    $('#videoUrl').value = '';
    $('#videoTitle').value = '';
    loadCare();
  } catch (err) { toast(err.message); }
});
$('#syncBtn').addEventListener('click', async () => {
  const b = $('#syncBtn');
  b.disabled = true;
  b.textContent = t('adm.syncing');
  try {
    const { result } = await api('/api/admin/care/sync', { method: 'POST' });
    toast(Object.entries(result).map(([k, v]) => `${t(`topic.${k}`)}: ${v}`).join(' · '));
    loadCare();
  } catch (err) { toast(err.message); }
  b.disabled = false;
  b.textContent = t('adm.sync');
});

// Til almashganda joriy bo'limni qayta yuklaymiz
onLangChange(() => {
  const cur = document.querySelector('#adminNav button[aria-current="page"]')?.dataset.sec;
  if (token && cur) loaders[cur]().catch(() => {});
});

if (token) start();
