// ONLAYN NAVBAT + HAFTALIK JADVAL + USTALAR ISHLARI (portfolio).
// Mijoz kun va soatni tanlaydi: bo'sh bo'lsa — darhol tasdiqlanadi ("sizni kutamiz"), band bo'lsa — bo'sh soatlar taklif qilinadi.
// Jadvalda kim qaysi vaqtga yozilgani ko'rinadi: usta o'z mijozlarining ismini, boshqalar faqat "band" ni ko'radi.
import { t, getLang, onLangChange } from './i18n.js';
import { fmtDate } from './format.js';

const $ = (s) => document.querySelector(s);
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const store = (k) => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
const toMin = (hhmm) => { const [h, m] = hhmm.split(':').map(Number); return h * 60 + m; };
const fromMin = (m) => `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;
const addDays = (d, n) => new Date(Date.parse(`${d}T00:00:00Z`) + n * 86400_000).toISOString().slice(0, 10);
const dayDate = (d) => new Date(`${d}T12:00:00`);

// Fason -> tavsiya qilinadigan xizmat
const SERVICE_FOR = {
  hair: (s) => (s === 'full' ? 'color' : 'balayage'),
  brow: (s) => (s === 'lami' ? 'brow_lami' : 'brow_pmu'),
  lip: () => 'lips',
  nails: () => 'nails',
  henna: () => 'henna',
};

/**
 * @param {{ toast: (m: string) => void, showView: (v: string) => void, styleLabel: (cat: string, key: string) => string }} o
 */
export function initBooking({ toast, showView, styleLabel }) {
  const S = {
    services: [], hours: { start: '09:00', end: '20:00', step: 30 }, today: null,
    masters: [], service: null, masterId: null, date: null, time: null, slots: [],
    weekFrom: null, loaded: false,
  };
  const auth = () => ({ token: store('mirra.token'), me: store('mirra.me') });

  async function api(path, opts = {}) {
    const { token } = auth();
    let res;
    try {
      res = await fetch(path, {
        ...opts,
        headers: { ...(opts.body && typeof opts.body === 'string' ? { 'content-type': 'application/json' } : {}), ...(token ? { authorization: `Bearer ${token}` } : {}), 'x-lang': getLang(), ...opts.headers },
      });
    } catch { throw Object.assign(new Error(t('err.offline')), { status: 0 }); }
    const data = await res.json().catch(() => ({}));
    if (data.error === 'offline') throw Object.assign(new Error(t('err.offline')), { status: 0 });
    if (!res.ok) throw Object.assign(new Error(res.status === 401 ? t('err.session') : res.status >= 500 || !data.error ? t('pf.failed') : data.error), { status: res.status, data });
    return data;
  }

  // ---------------------------------------------------------------- yuklash
  async function load() {
    const [svc, ms] = await Promise.all([api('/api/services'), api('/api/schedule?days=1')]);
    S.services = svc.services; S.hours = svc.hours; S.today = svc.today;
    S.masters = ms.masters;
    S.service ??= S.services[0]?.id;
    S.date ??= S.today;
    S.weekFrom ??= S.today;
    const { me } = auth();
    if (me?.role === 'master') S.masterId = me.id;
    S.masterId ??= S.masters[0]?.id;
    S.loaded = true;
    renderSelects();
    renderDays();
    await Promise.all([loadSlots(), loadTable()]);
    renderRole();
  }

  function renderRole() {
    const { me } = auth();
    const isMaster = me?.role === 'master';
    $('#apLoginHint').hidden = Boolean(me);
    $('#apMasterHint').hidden = !isMaster;
    $('#apWorks').hidden = !isMaster;
    $('#apConfirm').hidden = isMaster || me?.role === 'admin';
    if (isMaster) loadMine();
  }

  function renderSelects() {
    const sv = $('#apService');
    sv.innerHTML = '';
    for (const s of S.services) {
      const o = el('option', '', `${t(`svc.${s.id}`)} · ${t('bk.durationMin', { n: s.duration })}`);
      o.value = s.id;
      o.selected = s.id === S.service;
      sv.append(o);
    }
    const ms = $('#apMaster');
    ms.innerHTML = '';
    for (const m of S.masters) {
      const o = el('option', '', m.specialty ? `${m.name} — ${m.specialty}` : m.name);
      o.value = m.id;
      o.selected = m.id === S.masterId;
      ms.append(o);
    }
  }

  function renderDays() {
    const box = $('#apDays');
    box.innerHTML = '';
    for (let i = 0; i < 14; i++) {
      const d = addDays(S.today, i);
      const x = dayDate(d);
      const b = el('button', 'ap-day');
      b.type = 'button';
      b.setAttribute('role', 'radio');
      b.setAttribute('aria-checked', String(d === S.date));
      b.dataset.date = d;
      b.append(el('small', '', i === 0 ? t('ap.today') : i === 1 ? t('ap.tomorrow') : fmtDate(x, { weekday: true }).split(',')[0].slice(0, 3)), el('b', '', String(x.getDate())), el('small', '', fmtDate(x, { short: true }).replace(/^\d+[- ]/, '')));
      b.onclick = () => { S.date = d; S.time = null; renderDays(); loadSlots(); };
      box.append(b);
    }
  }

  async function loadSlots() {
    if (!S.masterId || !S.date) return;
    const box = $('#apSlots');
    box.setAttribute('aria-busy', 'true');
    try {
      const r = await api(`/api/slots?masterId=${encodeURIComponent(S.masterId)}&date=${S.date}&service=${S.service}`);
      S.slots = r.slots;
    } catch (e) { S.slots = []; toast(e.message); }
    box.removeAttribute('aria-busy');
    renderSlots();
  }

  function renderSlots() {
    const box = $('#apSlots');
    box.innerHTML = '';
    if (!S.slots.length) box.append(el('p', 'hint', t('ap.noSlots')));
    for (const s of S.slots) {
      const b = el('button', `ap-slot ${s.free ? 'free' : 'busy'}`, s.time);
      b.type = 'button';
      b.setAttribute('role', 'radio');
      b.setAttribute('aria-checked', String(s.time === S.time));
      if (!s.free) b.setAttribute('aria-label', `${s.time} — ${t('ap.busy')}`);
      b.onclick = () => pickTime(s.time);
      box.append(b);
    }
    $('#apConfirm').disabled = !S.time || !S.slots.find((x) => x.time === S.time)?.free;
  }

  // Band soatni bossa ham — darhol tushuntiramiz va eng yaqin bo'sh soatlarni taklif qilamiz
  function pickTime(time) {
    S.time = time;
    const slot = S.slots.find((x) => x.time === time);
    if (slot && !slot.free) showBusy(time, S.slots.filter((x) => x.free).map((x) => x.time));
    else showResult(null);
    renderSlots();
  }

  function nearest(time, free) {
    const m = toMin(time);
    return [...free].sort((a, b) => Math.abs(toMin(a) - m) - Math.abs(toMin(b) - m)).slice(0, 6).sort();
  }

  function showResult(kind, title, text, chips = []) {
    const box = $('#apResult');
    box.hidden = !kind;
    box.className = `ap-result ${kind ?? ''}`;
    box.innerHTML = '';
    if (!kind) return;
    box.append(el('b', '', title));
    if (text) box.append(el('p', '', text));
    if (chips.length) {
      const row = el('div', 'ap-chips');
      for (const c of chips) {
        const b = el('button', 'ap-slot free', c);
        b.type = 'button';
        b.onclick = () => pickTime(c);
        row.append(b);
      }
      box.append(row);
    }
  }

  function showBusy(time, free) {
    const when = `${fmtDate(dayDate(S.date))}, ${time}`;
    if (free.length) showResult('busy', t('ap.busyTitle', { when }), t('ap.busyFree'), nearest(time, free));
    else showResult('busy', t('ap.busyTitle', { when }), t('ap.dayFull'));
  }

  async function confirm() {
    const { me } = auth();
    if (!me) { toast(t('ap.needLogin')); showView('chat'); return; }
    if (!S.time) return;
    $('#apConfirm').disabled = true;
    try {
      const r = await api('/api/appointments', {
        method: 'POST',
        body: JSON.stringify({ masterId: S.masterId, service: S.service, date: S.date, time: S.time, note: $('#apNote').value }),
      });
      const master = S.masters.find((m) => m.id === S.masterId);
      showResult('ok', t('ap.okTitle'), t('ap.okText', { when: `${fmtDate(dayDate(r.booking.meta.date), { weekday: true })}, ${r.booking.meta.time}`, master: master?.name ?? '' }));
      $('#apNote').value = '';
      S.time = null;
      await Promise.all([loadSlots(), loadTable()]);
    } catch (e) {
      if (e.status === 409) { showBusy(S.time, e.data?.free ?? []); await Promise.all([loadSlots(), loadTable()]); }
      else if (e.status === 401) { toast(t('err.session')); showView('chat'); }
      else showResult('busy', e.message);
      renderSlots();
    }
  }

  // ---------------------------------------------------------------- haftalik jadval
  async function loadTable() {
    if (!S.masterId) return;
    let r;
    try { r = await api(`/api/schedule?from=${S.weekFrom}&days=7&masterId=${encodeURIComponent(S.masterId)}`); } catch (e) { toast(e.message); return; }
    const master = S.masters.find((m) => m.id === S.masterId);
    $('#apTableFor').textContent = master ? t('ap.tableFor', { name: master.name }) : '';
    $('#apRange').textContent = `${fmtDate(dayDate(r.days[0]), { short: true })} – ${fmtDate(dayDate(r.days.at(-1)), { short: true })}`;
    $('#apPrev').disabled = r.days[0] <= S.today;
    const step = r.hours.step, start = toMin(r.hours.start), end = toMin(r.hours.end);
    const rows = [];
    for (let m = start; m < end; m += step) rows.push(m);
    const tbl = $('#apTable');
    tbl.innerHTML = '';
    const head = el('tr');
    head.append(el('th', 'corner', ''));
    for (const d of r.days) {
      const th = el('th', d === S.today ? 'today' : '');
      th.scope = 'col';
      th.append(el('small', '', fmtDate(dayDate(d), { weekday: true }).split(',')[0]), el('b', '', fmtDate(dayDate(d), { short: true })));
      head.append(th);
    }
    const thead = el('thead'); thead.append(head); tbl.append(thead);
    const body = el('tbody');
    const covered = new Set();
    const at = new Map(r.items.map((i) => [`${i.date} ${i.time}`, i]));
    for (const m of rows) {
      const tr = el('tr');
      const th = el('th', '', fromMin(m));
      th.scope = 'row';
      tr.append(th);
      for (const d of r.days) {
        const key = `${d} ${fromMin(m)}`;
        if (covered.has(key)) continue;
        const item = at.get(key) ?? r.items.find((i) => i.date === d && toMin(i.time) < m + step && toMin(i.time) > m);
        const td = el('td');
        if (item) {
          const span = Math.max(1, Math.ceil((toMin(item.time) + item.duration - m) / step));
          td.rowSpan = Math.min(span, (end - m) / step);
          for (let k = 1; k < span; k++) covered.add(`${d} ${fromMin(m + k * step)}`);
          td.className = `busy${item.mine ? ' mine' : ''}`;
          const who = item.client ?? (item.mine ? t('ap.you') : t('ap.busy'));
          td.append(el('b', '', `${item.time} · ${who}`));
          if (item.service) td.append(el('small', '', item.service));
          td.title = `${item.time}–${fromMin(toMin(item.time) + item.duration)} ${who}`;
        } else {
          const past = d < S.today;
          td.className = past ? 'past' : 'free';
          if (!past && auth().me?.role !== 'master') {
            td.tabIndex = 0;
            td.setAttribute('role', 'button');
            td.setAttribute('aria-label', `${fmtDate(dayDate(d))}, ${fromMin(m)} — ${t('ap.free')}`);
            const go = () => { S.date = d; renderDays(); loadSlots().then(() => pickTime(fromMin(m))); $('#apSlots').scrollIntoView({ behavior: 'smooth', block: 'center' }); };
            td.onclick = go;
            td.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } };
          }
        }
        tr.append(td);
      }
      body.append(tr);
    }
    tbl.append(body);
  }

  // ---------------------------------------------------------------- ustaning ishlari (boshqaruv)
  const CATS = ['hair', 'brow', 'lip', 'nails', 'henna'];
  let STYLES = null;
  async function styles() {
    if (!STYLES) STYLES = (await api('/api/portfolio?category=hair&style=none')).styles;
    return STYLES;
  }
  async function fillPfSelects() {
    const st = await styles();
    const cat = $('#pfCategory');
    if (!cat.options.length) {
      for (const c of CATS) { const o = el('option', '', t(`item.${c}`)); o.value = c; cat.append(o); }
    }
    const sel = $('#pfStyle');
    sel.innerHTML = '';
    for (const k of st[cat.value]) { const o = el('option', '', styleLabel(cat.value, k)); o.value = k; sel.append(o); }
  }
  async function loadMine() {
    await fillPfSelects();
    const { me } = auth();
    const r = await api(`/api/portfolio?masterId=${encodeURIComponent(me.id)}`);
    const grid = $('#pfMine');
    grid.innerHTML = '';
    if (!r.items.length) grid.append(el('p', 'hint', t('pf.empty')));
    for (const it of r.items) {
      const card = el('figure', 'pf-item');
      const img = el('img'); img.src = it.image; img.alt = it.caption || styleLabel(it.category, it.style); img.loading = 'lazy';
      const cap = el('figcaption', '', `${t(`item.${it.category}`)} · ${styleLabel(it.category, it.style)}`);
      const del = el('button', 'icon-btn pf-del', '✕');
      del.type = 'button';
      del.setAttribute('aria-label', t('pf.delete'));
      del.onclick = async () => {
        if (!window.confirm(t('pf.confirmDelete'))) return;
        try { await api(`/api/portfolio/${it.id}`, { method: 'DELETE' }); loadMine(); } catch (e) { toast(e.message); }
      };
      card.append(img, cap, del);
      grid.append(card);
    }
  }
  $('#pfCategory').addEventListener('change', fillPfSelects);
  $('#pfFile').addEventListener('change', () => { const f = $('#pfFile').files[0]; $('#pfFileName').textContent = f ? f.name : t('pf.noFile'); });
  $('#pfForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    $('#pfError').textContent = '';
    const file = $('#pfFile').files[0];
    if (!file) { $('#pfError').textContent = t('pf.needPhoto'); return; }
    $('#pfAdd').disabled = true;
    try {
      const blob = await downscale(file, 1600).catch(() => { throw new Error(t('pf.badPhoto')); });
      const up = await api('/api/upload', { method: 'POST', body: blob, headers: { 'content-type': 'image/jpeg' } });
      await api('/api/portfolio', { method: 'POST', body: JSON.stringify({ category: $('#pfCategory').value, style: $('#pfStyle').value, image: up.url, caption: $('#pfCaption').value }) });
      $('#pfFile').value = ''; $('#pfCaption').value = ''; $('#pfFileName').textContent = t('pf.noFile');
      toast(t('pf.added'));
      loadMine();
    } catch (err) { $('#pfError').textContent = err.message; }
    $('#pfAdd').disabled = false;
  });

  // ---------------------------------------------------------------- boshqaruv
  $('#apService').addEventListener('change', (e) => { S.service = e.target.value; S.time = null; showResult(null); loadSlots(); });
  $('#apMaster').addEventListener('change', (e) => { S.masterId = e.target.value; S.time = null; showResult(null); loadSlots(); loadTable(); });
  $('#apConfirm').addEventListener('click', confirm);
  $('#apLogin').addEventListener('click', () => showView('chat'));
  $('#apPrev').addEventListener('click', () => { S.weekFrom = addDays(S.weekFrom, -7) < S.today ? S.today : addDays(S.weekFrom, -7); loadTable(); });
  $('#apNext').addEventListener('click', () => { S.weekFrom = addDays(S.weekFrom, 7); loadTable(); });
  onLangChange(() => { if (S.loaded) { renderSelects(); renderDays(); renderSlots(); loadTable(); renderRole(); } });

  // ---------------------------------------------------------------- ko'zgudagi "Ustalar ishlari"
  let workItem = null;
  $('#workBook').addEventListener('click', () => {
    $('#workDialog').close();
    if (workItem) open({ masterId: workItem.master_id, service: SERVICE_FOR[workItem.category]?.(workItem.style) });
  });

  const cache = new Map();
  async function renderWorks(container, category, styleKeys) {
    const keys = [...new Set(styleKeys.filter(Boolean))];
    const sig = `${category}:${keys.join(',')}:${getLang()}`;
    if (container.dataset.sig === sig) return;
    container.dataset.sig = sig;
    const lists = await Promise.all(keys.map(async (k) => {
      const ck = `${category}:${k}`;
      if (!cache.has(ck) || Date.now() - cache.get(ck).at > 60_000) {
        const r = await fetch(`/api/portfolio?category=${category}&style=${k}`).then((x) => x.json()).catch(() => ({ items: [] }));
        cache.set(ck, { at: Date.now(), items: r.items ?? [] });
      }
      return cache.get(ck).items;
    }));
    if (container.dataset.sig !== sig) return;
    const items = [...new Map(lists.flat().map((i) => [i.id, i])).values()].slice(0, 12);
    container.innerHTML = '';
    const head = el('p', 'label', `${t('pf.works')} · ${keys.map((k) => styleLabel(category, k)).join(', ')}`);
    container.append(head);
    if (!items.length) { container.append(el('p', 'hint small', t('pf.none'))); return; }
    const row = el('div', 'works-row');
    for (const it of items) {
      const b = el('button', 'work');
      b.type = 'button';
      const img = el('img'); img.src = it.image; img.alt = it.caption || styleLabel(it.category, it.style); img.loading = 'lazy';
      b.append(img, el('span', '', it.master_name));
      b.onclick = () => {
        workItem = it;
        $('#workMaster').textContent = it.master_name;
        $('#workImg').src = it.image;
        $('#workImg').alt = it.caption || '';
        $('#workMeta').textContent = [it.master_specialty, `${t(`item.${it.category}`)} · ${styleLabel(it.category, it.style)}`, it.caption].filter(Boolean).join(' — ');
        $('#workDialog').showModal();
      };
      row.append(b);
    }
    container.append(row);
  }

  async function open({ masterId, service } = {}) {
    if (masterId) S.masterId = masterId;
    if (service) S.service = service;
    S.time = null;
    showView('booking');
  }

  return {
    open,
    renderWorks,
    async onShow() {
      const note = document.querySelector('#apNotice');
      try {
        if (!S.loaded) await load();
        else { const { me } = auth(); if (me?.role === 'master') S.masterId = me.id; renderSelects(); renderRole(); await Promise.all([loadSlots(), loadTable()]); }
        if (note) note.hidden = true;
      } catch (e) {
        // Internet yo'q: bo'sh ro'yxat o'rniga tushunarli xabar; internet qaytsa o'zi qayta yuklanadi
        if (note && e.status === 0) { note.hidden = false; note.textContent = t('ap.offline'); }
        else toast(e.message);
      }
    },
  };
}

async function downscale(file, max) {
  // (portfolio rasmi serverga yuborishdan oldin kichraytiriladi)
  const img = new Image();
  img.src = URL.createObjectURL(file);
  await img.decode();
  const s = Math.min(1, max / Math.max(img.naturalWidth, img.naturalHeight));
  const c = document.createElement('canvas');
  c.width = Math.round(img.naturalWidth * s);
  c.height = Math.round(img.naturalHeight * s);
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
  URL.revokeObjectURL(img.src);
  return new Promise((r, j) => c.toBlob((b) => (b ? r(b) : j(new Error('encode'))), 'image/jpeg', 0.88));
}

