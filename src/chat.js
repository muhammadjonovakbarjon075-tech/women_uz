// MIRRA CHAT — usta va mijoz o'rtasida real vaqtli suhbat.
// WebSocket orqali: xabar, "yozmoqda…", o'qildi, onlayn holat. Uzilsa avtomatik qayta ulanadi.
// Ko'zgu bilan integratsiya: "✦" tugmasi joriy obrazni (surat + aniq retsept) kartochka sifatida yuboradi.

import { fmtTime, fmtDayLabel as fmtDay, fmtDate, fmtSum } from './format.js';

const $ = (s) => document.querySelector(s);
const el = (tag, cls, text) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
};
const store = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
  del(k) { try { localStorage.removeItem(k); } catch {} },
};
const initials = (name) => name.split(/\s+/).map((w) => w[0]).slice(0, 2).join('').toUpperCase();
const preview = (m) => !m ? 'Suhbat boshlandi'
  : m.kind === 'image' ? '📷 Rasm'
  : m.kind === 'look' ? '✦ Obraz kartasi'
  : m.kind === 'booking' ? '📅 Band qilish taklifi'
  : m.body;

const QUICK = {
  client: ['Salom! Shu obraz menga mos keladimi?', 'Narxi qancha bo\'ladi?', 'Qachon bo\'shsiz?', 'Rahmat! 🌸'],
  master: ['Assalomu alaykum! Albatta yordam beraman', 'Hozirgi sochingizni kunduzgi yorug\'likda suratga oling', 'Bu rang uchun avval blondlash kerak', 'Sizni kutaman! 🌸'],
};

export function initChat({ getLook, toast, showChat }) {
  const S = {
    token: store.get('mirra.token'),
    me: store.get('mirra.me'),
    role: 'client',
    convs: [],
    active: null,          // conversation object
    messages: new Map(),   // convId -> []
    ws: null,
    retry: 0,
    typingTimer: null,
    lastTypingSent: 0,
    pendingLook: false,    // ustani tanlagandan keyin obraz yuborilsinmi
  };

  // ---------------------------------------------------------------- API
  async function api(path, opts = {}) {
    const res = await fetch(path, {
      ...opts,
      headers: { ...(opts.body && !(opts.body instanceof Blob) ? { 'content-type': 'application/json' } : {}), ...(S.token ? { authorization: `Bearer ${S.token}` } : {}), ...opts.headers },
    });
    const data = await res.json().catch(() => ({}));
    if (res.status === 401) { logout(); throw new Error('Sessiya tugadi, qayta kiring'); }
    if (!res.ok) throw new Error(data.error || `Xatolik (${res.status})`);
    return data;
  }

  // ---------------------------------------------------------------- KIRISH
  const roleSeg = $('#roleSeg');
  roleSeg.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    S.role = b.dataset.v;
    roleSeg.querySelectorAll('button').forEach((x) => x.setAttribute('aria-checked', String(x === b)));
    $('#specField').hidden = S.role !== 'master';
  });

  // Qaysi kirish usullari yoqilgan (server sozlamasiga qarab)
  fetch('/api/auth/methods').then((r) => r.json()).then((m) => {
    $('#btnTelegram').hidden = !m.telegram;
    $('#btnSms').hidden = !m.sms;
    if (m.telegram && m.sms) $('#btnSms').className = 'btn ghost wide';
  }).catch(() => { $('#btnSms').hidden = false; });

  const loginData = () => ({ role: S.role, name: $('#loginName').value.trim(), phone: $('#loginPhone').value, specialty: $('#loginSpec').value.trim(), consent: $('#loginConsent').checked });
  const loginError = (t) => ($('#loginError').textContent = t);
  const showStep = (step) => {
    $('#loginForm').hidden = step !== 'form';
    $('#codeForm').hidden = step !== 'code';
    $('#tgWait').hidden = step !== 'tg';
  };
  function loggedIn({ user, token }) {
    S.token = token; S.me = user;
    store.set('mirra.token', token); store.set('mirra.me', user);
    showStep('form');
    start();
  }

  // ----- SMS kod
  let resendTimer;
  function startResendTimer(sec = 60) {
    const b = $('#btnResend');
    clearInterval(resendTimer);
    let left = sec;
    b.disabled = true;
    b.textContent = `Qayta yuborish (${left})`;
    resendTimer = setInterval(() => {
      left--;
      if (left <= 0) { clearInterval(resendTimer); b.disabled = false; b.textContent = 'Qayta yuborish'; }
      else b.textContent = `Qayta yuborish (${left})`;
    }, 1000);
  }
  async function requestCode() {
    const d = loginData();
    const r = await api('/api/auth/request', { method: 'POST', body: JSON.stringify({ role: d.role, phone: d.phone, consent: d.consent }) });
    $('#codePhone').textContent = d.phone;
    $('#devCode').hidden = !r.devCode;
    if (r.devCode) $('#devCode').textContent = `Demo rejim (SMS ulanmagan): kodingiz ${r.devCode}`;
    $('#codeError').textContent = '';
    $('#codeInput').value = '';
    showStep('code');
    $('#codeInput').focus();
    startResendTimer();
  }
  $('#loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    loginError('');
    const d = loginData();
    if (!d.name && d.role === 'client') return loginError('Ismingizni kiriting');
    if (d.phone.replace(/\D/g, '').length < 9) return loginError('Telefon raqamini to\'liq kiriting');
    if (!d.consent) return loginError('Davom etish uchun maxfiylik siyosatiga rozilik bering');
    try { await requestCode(); } catch (err) { loginError(err.message); }
  });
  $('#codeForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    $('#codeError').textContent = '';
    try {
      loggedIn(await api('/api/auth/verify', { method: 'POST', body: JSON.stringify({ ...loginData(), code: $('#codeInput').value }) }));
    } catch (err) { $('#codeError').textContent = err.message; }
  });
  $('#codeInput').addEventListener('input', (e) => {
    e.target.value = e.target.value.replace(/\D/g, '').slice(0, 6);
    if (e.target.value.length === 6) $('#codeForm').requestSubmit();
  });
  $('#btnBackPhone').addEventListener('click', () => showStep('form'));
  $('#btnResend').addEventListener('click', () => requestCode().catch((err) => ($('#codeError').textContent = err.message)));

  // ----- Telegram (bepul)
  let tgPoll;
  $('#btnTelegram').addEventListener('click', async () => {
    loginError('');
    const d = loginData();
    if (!d.name && d.role === 'client') return loginError('Ismingizni kiriting');
    if (!d.consent) return loginError('Davom etish uchun maxfiylik siyosatiga rozilik bering');
    try {
      const { nonce, url } = await api('/api/auth/telegram/start', { method: 'POST', body: JSON.stringify(d) });
      $('#tgLink').href = url;
      showStep('tg');
      window.open(url, '_blank', 'noopener');
      clearInterval(tgPoll);
      tgPoll = setInterval(async () => {
        const res = await fetch(`/api/auth/telegram/poll?nonce=${nonce}`).catch(() => null);
        if (!res || res.status === 202) return;
        clearInterval(tgPoll);
        const data = await res.json().catch(() => ({}));
        if (res.ok) loggedIn(data);
        else { showStep('form'); loginError(data.error || 'Kirib bo\'lmadi'); }
      }, 2000);
    } catch (err) { loginError(err.message); }
  });
  $('#btnTgCancel').addEventListener('click', () => { clearInterval(tgPoll); showStep('form'); });

  $('#btnLogout').addEventListener('click', logout);
  function logout() {
    store.del('mirra.token'); store.del('mirra.me');
    S.token = null; S.me = null; S.active = null; S.convs = []; S.messages.clear();
    S.ws?.close(); S.ws = null;
    $('#chatApp').hidden = true;
    $('#chatLogin').hidden = false;
    updateBadge();
  }

  // ---------------------------------------------------------------- START
  async function start() {
    $('#chatLogin').hidden = true;
    $('#chatApp').hidden = false;
    const me = S.me;
    $('#meName').textContent = me.name;
    $('#meRole').textContent = me.role === 'master' ? `Usta · ${me.specialty || 'go\'zallik mutaxassisi'}` : 'Mijoz';
    const av = $('#meAvatar');
    av.textContent = initials(me.name);
    av.classList.toggle('client', me.role === 'client');
    $('#btnNewChat').hidden = me.role !== 'client';
    $('#btnBooking').hidden = me.role !== 'master';
    $('#emptyHint').textContent = me.role === 'master'
      ? 'Mijozlar sizga yozganda suhbatlar shu yerda paydo bo\'ladi.'
      : 'Chap tomondan suhbatni tanlang yoki "Usta tanlash" tugmasini bosing.';
    renderQuick();
    connect();
    setupNotify();
    await loadConvs();
    loadUpcoming();
  }

  // ---------------------------------------------------------------- YAQIN YOZILISHLAR
  const MON = ['yan', 'fev', 'mar', 'apr', 'may', 'iyn', 'iyl', 'avg', 'sen', 'okt', 'noy', 'dek'];
  let upSeq = 0;
  async function loadUpcoming() {
    const seq = ++upSeq; // faqat eng oxirgi so'rov natijasini chizamiz (javoblar tartibsiz kelishi mumkin)
    try {
      const { bookings } = await api('/api/bookings');
      if (seq !== upSeq) return;
      const ul = $('#upcomingList');
      ul.innerHTML = '';
      $('#upcoming').hidden = !bookings.length;
      for (const b of bookings) {
        const li = el('li');
        const btn = el('button', 'up-item');
        btn.type = 'button';
        const [, mo, d] = b.meta.date.split('-').map(Number);
        const date = el('span', 'up-date');
        date.append(el('b', '', String(d)), el('small', '', MON[mo - 1]));
        const info = el('span', 'up-info');
        info.append(el('b', '', `${b.meta.time} · ${b.meta.service}`), el('span', '', b.other_name));
        if (b.meta.status === 'pending') info.append(el('span', 'pend', 'Javob kutilmoqda'));
        else if (b.meta.payment?.status === 'paid') info.append(el('span', '', '✓ Oldindan to\'langan'));
        btn.append(date, info);
        btn.addEventListener('click', () => {
          const c = S.convs.find((x) => x.id === b.conv_id);
          if (c) openConv(c);
        });
        li.append(btn);
        ul.append(li);
      }
    } catch (e) { console.warn(e); }
  }

  // ---------------------------------------------------------------- HISOBNI O'CHIRISH
  $('#btnDeleteAccount').addEventListener('click', async () => {
    if (!window.confirm('Hisobingiz, barcha suhbatlaringiz va yuborgan rasmlaringiz butunlay o\'chiriladi. Davom etasizmi?')) return;
    try {
      await api('/api/me', { method: 'DELETE' });
      logout();
      toast('Hisobingiz o\'chirildi');
    } catch (e) { toast(e.message); }
  });

  // ---------------------------------------------------------------- BILDIRISHNOMALAR (Web Push — bepul)
  const pushSupported = () => 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
  async function subscribePush() {
    const reg = await navigator.serviceWorker.ready;
    const { key } = await api('/api/push/key');
    const b64 = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/') + '='.repeat((4 - (s.length % 4)) % 4)), (c) => c.charCodeAt(0));
    const sub = (await reg.pushManager.getSubscription()) ?? (await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b64(key) }));
    await api('/api/push/subscribe', { method: 'POST', body: JSON.stringify(sub.toJSON()) });
  }
  function setupNotify() {
    const btn = $('#btnNotify');
    if (!pushSupported()) { btn.hidden = true; return; }
    if (Notification.permission === 'granted') { btn.hidden = true; subscribePush().catch((e) => console.warn('push:', e)); return; }
    btn.hidden = Notification.permission === 'denied';
    btn.onclick = async () => {
      const perm = await Notification.requestPermission();
      if (perm === 'granted') {
        try { await subscribePush(); toast('🔔 Bildirishnomalar yoqildi'); } catch (e) { toast('Bildirishnomani yoqib bo\'lmadi'); console.warn(e); }
      }
      btn.hidden = true;
    };
  }

  async function loadConvs() {
    try {
      const { conversations } = await api('/api/conversations');
      S.convs = conversations;
      renderConvs();
    } catch (e) { console.warn(e); }
  }

  // ---------------------------------------------------------------- WEBSOCKET
  function connect() {
    if (!S.token) return;
    const proto = location.protocol === 'https:' ? 'wss' : 'ws';
    const ws = new WebSocket(`${proto}://${location.host}/ws?token=${encodeURIComponent(S.token)}`);
    S.ws = ws;
    setConn('Ulanmoqda…');
    ws.onopen = () => {
      S.retry = 0;
      setConn('');
      // Uzilish paytida kelgan xabarlarni olish
      loadConvs();
      if (S.active) loadMessages(S.active.id, true);
    };
    ws.onmessage = (e) => handle(JSON.parse(e.data));
    ws.onclose = (e) => {
      if (S.ws !== ws) return;
      if (e.code === 4001) return logout();
      setConn('Aloqa uzildi. Qayta ulanmoqda…');
      const delay = Math.min(15000, 800 * 2 ** S.retry++);
      setTimeout(() => S.token && S.ws === ws && connect(), delay);
    };
  }
  const setConn = (t) => ($('#connState').textContent = t);
  const send = (ev) => {
    if (S.ws?.readyState === 1) { S.ws.send(JSON.stringify(ev)); return true; }
    toast('Aloqa yo\'q. Internetni tekshiring.');
    return false;
  };

  function handle(ev) {
    if (ev.type === 'message') {
      const m = ev.message;
      const list = S.messages.get(m.conv_id);
      if (list) {
        const i = list.findIndex((x) => x.pending && x.client_id === m.client_id);
        if (i >= 0) list[i] = m; else list.push(m);
      }
      const conv = S.convs.find((c) => c.id === m.conv_id);
      if (!conv) { loadConvs(); } else {
        conv.last = m; conv.activity = m.created_at;
        if (m.sender_id !== S.me.id && !(isViewing(m.conv_id))) conv.unread++;
        S.convs.sort((a, b) => b.activity - a.activity);
      }
      if (S.active?.id === m.conv_id) {
        renderMessages();
        if (m.sender_id !== S.me.id) { hideTyping(); markRead(); }
      } else if (m.sender_id !== S.me.id) {
        notify(m);
      }
      renderConvs();
    }
    if (ev.type === 'message_update' || (ev.type === 'message' && ev.message.kind === 'booking')) loadUpcoming();
    if (ev.type === 'message_update') {
      const list = S.messages.get(ev.message.conv_id);
      const i = list?.findIndex((x) => x.id === ev.message.id) ?? -1;
      if (i >= 0) { list[i] = ev.message; if (S.active?.id === ev.message.conv_id) renderMessages(); }
      if (ev.message.meta?.status === 'accepted') toast('✓ Band qilish tasdiqlandi');
    }
    if (ev.type === 'typing' && S.active?.id === ev.convId) showTyping();
    if (ev.type === 'read') {
      const list = S.messages.get(ev.convId);
      list?.forEach((m) => { if (m.sender_id === S.me.id && !m.read_at) m.read_at = ev.at; });
      if (S.active?.id === ev.convId) renderMessages(false);
    }
    if (ev.type === 'presence') {
      S.convs.forEach((c) => { if (c.other.id === ev.userId) c.online = ev.online; });
      renderConvs();
      if (S.active?.other.id === ev.userId) renderPeer();
    }
    if (ev.type === 'error') toast(ev.error);
  }

  const isViewing = (convId) => S.active?.id === convId && !document.hidden && !$('#view-chat').hidden;

  function notify(m) {
    const conv = S.convs.find((c) => c.id === m.conv_id);
    toast(`${conv?.other.name ?? 'Yangi xabar'}: ${preview(m).slice(0, 40)}`);
    if (document.hidden && 'Notification' in window && Notification.permission === 'granted') {
      new Notification(conv?.other.name ?? 'MIRRA', { body: preview(m) });
    }
  }

  // ---------------------------------------------------------------- SUHBATLAR RO'YXATI
  $('#convSearch').addEventListener('input', renderConvs);
  function renderConvs() {
    const ul = $('#convList');
    ul.innerHTML = '';
    const q = $('#convSearch').value.trim().toLowerCase();
    const list = S.convs.filter((c) => !q || c.other.name.toLowerCase().includes(q));
    if (!list.length) {
      ul.append(el('li', 'list-empty', S.me?.role === 'client' ? 'Hali suhbat yo\'q. Ustani tanlang va obrazingizni yuboring.' : 'Hali xabarlar yo\'q.'));
    }
    for (const c of list) {
      const li = el('li');
      const b = el('button', 'conv');
      b.setAttribute('aria-current', String(S.active?.id === c.id));
      const av = el('span', `avatar${c.other.role === 'client' ? ' client' : ''}`, initials(c.other.name));
      av.dataset.online = String(!!c.online);
      const mid = el('div', 'mid');
      mid.append(el('b', '', c.other.name), el('span', '', preview(c.last)));
      const side = el('div', 'side');
      side.append(el('span', '', c.last ? fmtTime(c.last.created_at) : ''));
      if (c.unread) side.append(el('span', 'badge', String(c.unread)));
      b.append(av, mid, side);
      b.addEventListener('click', () => openConv(c));
      li.append(b);
      ul.append(li);
    }
    updateBadge();
  }

  function updateBadge() {
    const n = S.convs.reduce((a, c) => a + (c.unread || 0), 0);
    const b = $('#unreadBadge');
    b.hidden = !n;
    b.textContent = String(n);
  }

  // ---------------------------------------------------------------- USTALAR KATALOGI
  $('#btnNewChat').addEventListener('click', () => openMasters(false));
  async function openMasters(withLook) {
    S.pendingLook = withLook;
    $('#mastersHint').textContent = withLook ? 'Obrazingizni qaysi ustaga yuboramiz?' : 'Kim bilan suhbatlashmoqchisiz?';
    const ul = $('#mastersList');
    ul.innerHTML = '';
    ul.append(el('li', 'list-empty', 'Yuklanmoqda…'));
    $('#mastersDialog').showModal();
    try {
      const { masters } = await api('/api/masters');
      ul.innerHTML = '';
      for (const m of masters) {
        const li = el('li', 'master-card');
        const av = el('span', 'avatar', initials(m.name));
        av.dataset.online = String(!!m.online);
        const info = el('div');
        const name = el('b', '', m.name);
        if (m.is_demo) name.append(el('span', 'demo', 'DEMO'));
        info.append(name, el('small', '', m.specialty || 'Go\'zallik ustasi'));
        if (m.rating) info.append(el('span', 'stars', `★ ${m.rating.toFixed(1)}`));
        const go = el('button', 'btn gold sm', withLook ? 'Yuborish' : 'Yozish');
        go.addEventListener('click', async () => {
          const { conversation } = await api('/api/conversations', { method: 'POST', body: JSON.stringify({ masterId: m.id }) });
          $('#mastersDialog').close();
          await loadConvs();
          const c = S.convs.find((x) => x.id === conversation.id) ?? { id: conversation.id, other: m, unread: 0, online: m.online };
          await openConv(c);
          if (S.pendingLook) { S.pendingLook = false; showChat?.(); sendLook(); }
        });
        li.append(av, info, go);
        ul.append(li);
      }
    } catch (e) {
      ul.innerHTML = '';
      ul.append(el('li', 'list-empty', e.message));
    }
  }

  // ---------------------------------------------------------------- SUHBAT
  async function openConv(c) {
    S.active = c;
    c.unread = 0;
    $('#threadEmpty').hidden = true;
    $('#threadInner').hidden = false;
    $('#chatApp').classList.add('open');
    renderPeer();
    renderConvs();
    hideTyping();
    await loadMessages(c.id);
    markRead();
    $('#msgInput').focus();
  }
  $('#btnBack').addEventListener('click', () => { $('#chatApp').classList.remove('open'); S.active = null; renderConvs(); });

  function renderPeer() {
    const o = S.active.other;
    $('#peerName').textContent = o.name;
    $('#peerStatus').textContent = S.active.online ? 'onlayn' : (o.role === 'master' ? (o.specialty || 'Usta') : 'Mijoz');
    const av = $('#peerAvatar');
    av.textContent = initials(o.name);
    av.classList.toggle('client', o.role === 'client');
    av.dataset.online = String(!!S.active.online);
  }

  const PAGE = 50;
  const hasMore = new Map();
  async function loadMessages(convId, refresh = false) {
    if (!S.messages.has(convId) || refresh) {
      const { messages } = await api(`/api/conversations/${convId}/messages`);
      hasMore.set(convId, messages.length >= PAGE);
      const pending = (S.messages.get(convId) ?? []).filter((m) => m.pending);
      S.messages.set(convId, [...messages, ...pending]);
    }
    if (S.active?.id === convId) renderMessages();
  }

  // Yuqoriga aylantirilganda eski xabarlarni yuklash
  let loadingOlder = false;
  $('#messages').addEventListener('scroll', async () => {
    const box = $('#messages');
    const conv = S.active;
    if (!conv || loadingOlder || box.scrollTop > 60 || !hasMore.get(conv.id)) return;
    const list = S.messages.get(conv.id) ?? [];
    const first = list.find((m) => !m.pending);
    if (!first) return;
    loadingOlder = true;
    try {
      const { messages } = await api(`/api/conversations/${conv.id}/messages?before=${first.created_at}`);
      hasMore.set(conv.id, messages.length >= PAGE);
      if (messages.length && S.active?.id === conv.id) {
        const prevHeight = box.scrollHeight;
        S.messages.set(conv.id, [...messages, ...list]);
        renderMessages(false);
        box.scrollTop = box.scrollHeight - prevHeight; // ko'rinish joyida qoladi
      }
    } catch (e) { console.warn(e); }
    loadingOlder = false;
  });

  function markRead() {
    if (S.active && isViewing(S.active.id)) send({ type: 'read', convId: S.active.id });
  }
  document.addEventListener('visibilitychange', markRead);

  const seen = new Set();
  function renderMessages(scroll = true) {
    const box = $('#messages');
    const firstPaint = !box.dataset.conv || box.dataset.conv !== S.active.id;
    box.dataset.conv = S.active.id;
    const atBottom = box.scrollHeight - box.scrollTop - box.clientHeight < 80;
    box.innerHTML = '';
    const list = S.messages.get(S.active.id) ?? [];
    if (!list.length) {
      box.append(el('div', 'day', S.me.role === 'client' ? 'Ustaga obrazingizni yuboring — ✦ tugmasi' : 'Mijozga birinchi bo\'lib yozing'));
    }
    if (hasMore.get(S.active.id)) box.append(el('div', 'older', '↑ Eski xabarlar uchun yuqoriga aylantiring'));
    let lastDay = '';
    for (const m of list) {
      const day = fmtDay(m.created_at);
      if (day !== lastDay) { box.append(el('div', 'day', day)); lastDay = day; }
      const node = renderMsg(m);
      const key = m.client_id || m.id;
      if (!seen.has(key)) { seen.add(key); if (!firstPaint) node.classList.add('enter'); }
      box.append(node);
    }
    if (scroll || atBottom) box.scrollTop = box.scrollHeight;
  }

  // Rasm yuklangach balandlik o'zgaradi — pastda turgan bo'lsak, pastda qolamiz
  function keepBottom() {
    const box = $('#messages');
    if (box.scrollHeight - box.scrollTop - box.clientHeight < 400) box.scrollTop = box.scrollHeight;
  }

  function renderMsg(m) {
    const mine = m.sender_id === S.me.id;
    const wrap = el('div', `msg${mine ? ' mine' : ''}${m.pending ? ' pending' : ''}`);
    if (m.kind === 'image') {
      const img = el('img', 'photo');
      img.src = m.meta.url; img.alt = 'Rasm';
      img.addEventListener('load', keepBottom, { once: true });
      img.addEventListener('click', () => lightbox(m.meta.url));
      wrap.append(img);
      if (m.body) wrap.append(el('div', 'bubble', m.body));
    } else if (m.kind === 'look') {
      wrap.append(lookCard(m));
    } else if (m.kind === 'booking') {
      wrap.append(bookingCard(m, mine));
    } else {
      wrap.append(el('div', 'bubble', m.body));
    }
    const meta = el('div', 'meta', m.pending ? 'yuborilmoqda…' : fmtTime(m.created_at));
    if (mine && !m.pending) meta.append(el('span', `rcpt${m.read_at ? ' read' : ''}`, m.read_at ? '✓✓' : '✓'));
    wrap.append(meta);
    return wrap;
  }

  function lookCard(m) {
    const card = el('div', 'look-card');
    if (m.meta?.image) {
      const img = el('img');
      img.src = m.meta.image; img.alt = 'Obraz surati';
      img.addEventListener('load', keepBottom, { once: true });
      img.addEventListener('click', () => lightbox(m.meta.image));
      card.append(img);
    }
    const body = el('div', 'lc-body');
    body.append(el('p', 'eyebrow', 'Obraz kartasi'), el('p', 'lc-title', m.body || 'Mening yangi obrazim'));
    for (const it of m.meta?.items ?? []) {
      const row = el('div', 'lc-row');
      const dot = el('i');
      if (it.color) dot.style.background = it.color;
      row.append(dot, el('span', '', it.label), el('b', '', it.value));
      body.append(row);
    }
    card.append(body);
    return card;
  }

  function bookingCard(m, mine) {
    const b = m.meta;
    const card = el('div', 'booking');
    card.append(el('p', 'eyebrow', 'Band qilish taklifi'), el('h4', '', b.service || 'Xizmat'));
    const dl = el('dl');
    const dateStr = fmtDate(new Date(`${b.date}T${b.time}`), { weekday: true });
    [['Sana', dateStr], ['Vaqt', b.time], ['Davomiylik', b.duration ? `${b.duration} daqiqa` : '—'], ['Narx', b.price ? fmtSum(b.price) : 'Kelishiladi']]
      .forEach(([k, v]) => dl.append(el('dt', '', k), el('dd', '', v)));
    card.append(dl);
    const label = { pending: 'Javob kutilmoqda', accepted: '✓ Tasdiqlandi', declined: 'Rad etildi' }[b.status];
    card.append(el('span', `status ${b.status}`, label));
    if (b.payment?.status === 'paid') {
      card.append(el('div', 'paid', `✓ Oldindan to'langan: ${fmtSum(b.payment.amount)} (${b.payment.provider === 'click' ? 'Click' : 'Payme'})`));
    } else if (b.status === 'accepted' && b.price && payCfg && (payCfg.payme || payCfg.click)) {
      const dep = Math.round((b.price * payCfg.depositPercent) / 100 / 100) * 100;
      const pay = el('div', 'pay');
      if (!mine && S.me.role === 'client') {
        pay.append(el('p', '', `Vaqtni band qilish uchun oldindan ${payCfg.depositPercent}%: ${fmtSum(dep)}`));
        const row = el('div', 'row');
        for (const prov of ['payme', 'click']) {
          if (!payCfg[prov]) continue;
          const btn = el('button', `btn ${prov}`, prov === 'payme' ? 'Payme' : 'Click');
          btn.type = 'button';
          btn.onclick = async () => {
            try {
              const { url } = await api('/api/orders', { method: 'POST', body: JSON.stringify({ bookingId: m.id, provider: prov }) });
              window.open(url, '_blank', 'noopener');
            } catch (err) { toast(err.message); }
          };
          row.append(btn);
        }
        pay.append(row);
      } else {
        pay.append(el('p', '', `Mijoz oldindan ${fmtSum(dep)} to'lashi kutilmoqda`));
      }
      card.append(pay);
    }
    if (!mine && S.me.role === 'client' && b.status === 'pending') {
      const act = el('div', 'actions');
      const yes = el('button', 'btn gold sm', 'Tasdiqlash');
      yes.type = 'button';
      const no = el('button', 'btn ghost sm', 'Boshqa vaqt');
      yes.onclick = () => send({ type: 'booking_reply', messageId: m.id, accept: true });
      no.onclick = () => {
        send({ type: 'booking_reply', messageId: m.id, accept: false });
        $('#msgInput').value = 'Boshqa vaqt mumkinmi? ';
        $('#msgInput').focus();
      };
      act.append(yes, no);
      card.append(act);
    }
    return card;
  }

  function lightbox(src) {
    $('#lightboxImg').src = src;
    $('#lightbox').showModal();
  }
  document.querySelectorAll('dialog').forEach((d) => {
    d.addEventListener('click', (e) => { if (e.target === d || e.target.closest('[data-close]')) d.close(); });
  });

  // ---------------------------------------------------------------- YOZISH
  const input = $('#msgInput');
  input.addEventListener('input', () => {
    input.style.height = 'auto';
    input.style.height = Math.min(140, input.scrollHeight) + 'px';
    const now = Date.now();
    if (S.active && now - S.lastTypingSent > 2000) { S.lastTypingSent = now; send({ type: 'typing', convId: S.active.id }); }
  });
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); $('#composer').requestSubmit(); }
  });
  $('#composer').addEventListener('submit', (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text || !S.active) return;
    sendMessage('text', text);
    input.value = '';
    input.style.height = 'auto';
  });

  function sendMessage(kind, body, meta = null) {
    const clientId = crypto.randomUUID();
    if (!send({ type: 'send', convId: S.active.id, kind, body, meta, clientId })) return;
    const list = S.messages.get(S.active.id) ?? [];
    list.push({ id: clientId, client_id: clientId, conv_id: S.active.id, sender_id: S.me.id, kind, body, meta, created_at: Date.now(), pending: true });
    S.messages.set(S.active.id, list);
    renderMessages();
  }

  function renderQuick() {
    const box = $('#quickReplies');
    box.innerHTML = '';
    for (const q of QUICK[S.me.role]) {
      const b = el('button', '', q);
      b.type = 'button';
      b.addEventListener('click', () => S.active && sendMessage('text', q));
      box.append(b);
    }
  }

  let typingHide;
  function showTyping() {
    $('#typing').hidden = false;
    clearTimeout(typingHide);
    typingHide = setTimeout(hideTyping, 3500);
  }
  function hideTyping() { $('#typing').hidden = true; }

  // Rasm biriktirish
  $('#attachInput').addEventListener('change', async (e) => {
    const file = e.target.files[0];
    e.target.value = '';
    if (!file || !S.active) return;
    try {
      const blob = await downscale(file, 1600);
      const { url } = await api('/api/upload', { method: 'POST', body: blob, headers: { 'content-type': blob.type } });
      sendMessage('image', '', { url });
    } catch (err) { toast(err.message); }
  });

  // Ko'zgudagi obrazni yuborish
  $('#btnSendLook').addEventListener('click', sendLook);
  async function sendLook() {
    const look = await getLook();
    if (!look) {
      toast('Avval "Ko\'zgu" bo\'limida obraz yarating');
      return;
    }
    try {
      const { url } = await api('/api/upload', { method: 'POST', body: look.blob, headers: { 'content-type': look.blob.type } });
      sendMessage('look', 'Mening yangi obrazim', { image: url, items: look.items });
    } catch (err) { toast(err.message); }
  }

  // Band qilish taklifi
  $('#btnBooking').addEventListener('click', () => {
    const d = new Date(Date.now() + 86400000);
    $('#bkDate').value = d.toISOString().slice(0, 10);
    $('#bkDate').min = new Date().toISOString().slice(0, 10);
    $('#bkTime').value = '11:00';
    $('#bookingDialog').showModal();
  });
  $('#bookingForm').addEventListener('submit', (e) => {
    e.preventDefault();
    if (!$('#bkService').value.trim() || !$('#bkDate').value || !$('#bkTime').value) return toast('Xizmat, sana va vaqtni kiriting');
    sendMessage('booking', '', {
      service: $('#bkService').value.trim(), date: $('#bkDate').value, time: $('#bkTime').value,
      duration: Number($('#bkDuration').value) || 0, price: Number($('#bkPrice').value) || 0, status: 'pending',
    });
    $('#bookingDialog').close();
  });

  // ---------------------------------------------------------------- tashqi API
  let payCfg = null;
  fetch('/api/payments/config').then((r) => r.json()).then((c) => { payCfg = c; if (S.active) renderMessages(false); }).catch(() => {});

  if (S.token && S.me) start();

  return {
    /** Ko'zgudagi "Ustaga yuborish" tugmasi */
    async shareLook() {
      if (!S.me) { toast('Avval chatga kiring'); return 'login'; }
      if (S.me.role !== 'client') { toast('Bu funksiya mijozlar uchun'); return; }
      openMasters(true);
    },
    onShow() {
      markRead();
      if ('Notification' in window && Notification.permission === 'default' && S.me) Notification.requestPermission().catch(() => {});
    },
  };
}

async function downscale(file, max) {
  const img = new Image();
  img.src = URL.createObjectURL(file);
  await img.decode();
  const s = Math.min(1, max / Math.max(img.naturalWidth, img.naturalHeight));
  const c = document.createElement('canvas');
  c.width = Math.round(img.naturalWidth * s);
  c.height = Math.round(img.naturalHeight * s);
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
  URL.revokeObjectURL(img.src);
  return new Promise((r) => c.toBlob(r, 'image/jpeg', 0.88));
}
