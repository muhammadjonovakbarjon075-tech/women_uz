// PARVARISH moduli: kundalik reja (checklist + ketma-ket kunlar), uy maskalari, YouTube'dagi eng foydali videolar.
import { CARE as CARE_UZ, EVIDENCE as EVIDENCE_UZ } from './care-data.js';
import { CARE_RU, EVIDENCE_RU } from './care-data-ru.js';
import { compact } from './format.js';
import { t, getLang, onLangChange } from './i18n.js';
import { sparkleAt } from './fx.js';

const CARE = () => (getLang() === 'ru' ? CARE_RU : CARE_UZ);
const EVIDENCE = () => (getLang() === 'ru' ? EVIDENCE_RU : EVIDENCE_UZ);

const $ = (s) => document.querySelector(s);
const el = (tag, cls, text) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
};
const today = () => new Date().toLocaleDateString('en-CA'); // YYYY-MM-DD, mahalliy vaqt
const KEY = 'mirra.care';
const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) ?? {}; } catch { return {}; } };
const save = (v) => { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch {} };

const TOPIC_ORDER = ['thick', 'growth', 'lashes', 'masks'];

export function initCare() {
  let topic = 'thick';
  let remote = { videos: {}, live: false };
  const state = load(); // { days: { 'YYYY-MM-DD': ['id', ...] }, plan: ['id', ...] }
  state.days ??= {};
  state.plan ??= ['th-massage', 'gr-condition', 'la-remove'];

  // Tablar
  const tabs = $('#careTabs');
  TOPIC_ORDER.forEach((tp) => {
    const b = el('button', 'care-tab', CARE()[tp].title);
    b.setAttribute('role', 'tab');
    b.dataset.t = tp;
    b.addEventListener('click', () => { topic = tp; render(); });
    tabs.append(b);
  });

  async function fetchVideos() {
    try {
      const r = await fetch('/api/care');
      if (r.ok) remote = await r.json();
    } catch { /* server yo'q bo'lsa — videolarsiz ishlaymiz */ }
    render();
  }

  function toggleDone(id) {
    const d = (state.days[today()] ??= []);
    const i = d.indexOf(id);
    i >= 0 ? d.splice(i, 1) : d.push(id);
    save(state);
    renderStreak();
  }
  function togglePlan(id) {
    const i = state.plan.indexOf(id);
    i >= 0 ? state.plan.splice(i, 1) : state.plan.push(id);
    save(state);
    render();
  }

  function streak() {
    // Rejadagi kamida bitta odat bajarilgan kunlar ketma-ketligi
    let n = 0;
    const d = new Date();
    if (!(state.days[today()]?.length)) d.setDate(d.getDate() - 1); // bugun hali boshlanmagan bo'lsa, kechadan sanaymiz
    for (;;) {
      const k = d.toLocaleDateString('en-CA');
      if (state.days[k]?.length) { n++; d.setDate(d.getDate() - 1); } else break;
    }
    return n;
  }

  function renderStreak() {
    const done = (state.days[today()] ?? []).filter((id) => state.plan.includes(id)).length;
    const pct = state.plan.length ? Math.round((done / state.plan.length) * 100) : 0;
    $('#streakNum').textContent = String(streak());
    $('#todayPct').textContent = `${pct}%`;
    $('#todayRing').style.strokeDasharray = `${pct} 100`;
    document.querySelectorAll('.habit').forEach((h) => {
      const isDone = (state.days[today()] ?? []).includes(h.dataset.id);
      h.classList.toggle('done', isDone);
      h.querySelector('.tick').setAttribute('aria-pressed', String(isDone));
    });
  }

  function evidence(ev, note) {
    const e = EVIDENCE()[ev];
    const b = el('span', `ev ${e.cls}`, e.label);
    if (note) b.title = note;
    return b;
  }

  function render() {
    tabs.querySelectorAll('button').forEach((b) => {
      b.setAttribute('aria-selected', String(b.dataset.t === topic));
      b.textContent = CARE()[b.dataset.t].title;
    });
    const body = $('#careBody');
    body.innerHTML = '';
    const data = CARE()[topic];
    const intro = el('p', 'care-lead', data.lead);
    body.append(intro);

    let i = 0;
    if (data.routine) {
      body.append(el('h3', 'care-h', t('care.routine')));
      const list = el('div', 'habits');
      for (const r of data.routine) {
        const card = el('article', 'habit rise');
        card.style.setProperty('--i', i++);
        card.dataset.id = r.id;
        const tick = el('button', 'tick', '');
        tick.setAttribute('aria-label', t('care.done', { title: r.title }));
        tick.addEventListener('click', () => {
          toggleDone(r.id);
          if ((state.days[today()] ?? []).includes(r.id)) sparkleAt(tick);
        });
        const main = el('div', 'habit-main');
        const top = el('div', 'habit-top');
        top.append(el('span', 'when', r.time), evidence(r.ev, r.note));
        main.append(top, el('h4', '', r.title), el('p', '', r.text));
        if (r.note) main.append(el('p', 'note', r.note));
        const inPlan = state.plan.includes(r.id);
        const plan = el('button', `plan${inPlan ? ' on' : ''}`, t(inPlan ? 'care.inPlan' : 'care.addPlan'));
        plan.addEventListener('click', () => togglePlan(r.id));
        main.append(plan);
        card.append(tick, main);
        list.append(card);
      }
      body.append(list);
    }

    if (data.masks) {
      body.append(el('h3', 'care-h', t('care.recipes')));
      const grid = el('div', 'masks');
      for (const m of data.masks) {
        const card = el('article', 'mask rise');
        card.style.setProperty('--i', i++);
        const head = el('div', 'mask-head');
        head.append(el('h4', '', m.name), evidence(m.ev, m.note));
        const facts = el('div', 'facts');
        [[t('care.for'), m.for], [t('care.time'), m.time], [t('care.freq'), m.freq]].forEach(([k, v]) => {
          const f = el('span');
          f.append(el('small', '', k), el('b', '', v));
          facts.append(f);
        });
        const ing = el('ul', 'ing');
        m.ingredients.forEach((x) => ing.append(el('li', '', x)));
        const steps = el('ol', 'steps');
        m.steps.forEach((x) => steps.append(el('li', '', x)));
        card.append(head, facts, el('p', 'label', t('care.ingredients')), ing, el('p', 'label', t('care.steps')), steps);
        if (m.note) card.append(el('p', 'note', m.note));
        grid.append(card);
      }
      body.append(grid);
    }

    // ---- YouTube
    const vHead = el('div', 'video-head');
    vHead.append(el('h3', 'care-h', t('care.videos')));
    const q = encodeURIComponent({ thick: 'маска для густоты волос', growth: 'рост волос маска', lashes: 'рост ресниц', masks: 'домашняя маска для волос' }[topic]);
    const yt = el('a', 'btn ghost sm', t('care.ytSearch'));
    yt.href = `https://www.youtube.com/results?search_query=${q}&sp=CAMSAhAB`; // CAM = ko'rishlar soni bo'yicha saralash
    yt.target = '_blank';
    yt.rel = 'noopener';
    vHead.append(yt);
    body.append(vHead);
    body.append(el('p', 'hint', t('care.ytNote')));
    const vids = remote.videos?.[topic] ?? [];
    if (!vids.length) {
      body.append(el('div', 'video-empty', t('care.noVideos')));
    } else {
      const grid = el('div', 'videos');
      vids.forEach((v, k) => {
        const a = el('a', 'video rise');
        a.style.setProperty('--i', k);
        a.href = `https://www.youtube.com/watch?v=${encodeURIComponent(v.youtube_id)}`;
        a.target = '_blank';
        a.rel = 'noopener';
        const th = el('div', 'thumb');
        const img = el('img');
        img.src = `https://i.ytimg.com/vi/${encodeURIComponent(v.youtube_id)}/hqdefault.jpg`;
        img.alt = '';
        img.loading = 'lazy';
        th.append(img, el('span', 'rank', `#${k + 1}`));
        if (v.pinned) th.append(el('span', 'pin', t('care.pinned')));
        const info = el('div', 'vinfo');
        info.append(el('b', '', v.title), el('small', '', v.channel ?? ''));
        const st = el('div', 'vstats');
        st.append(el('span', '', `👁 ${compact(v.views)}`), el('span', '', `♥ ${compact(v.likes)}`));
        if (v.views && v.likes != null) st.append(el('span', 'ratio', `${((v.likes / v.views) * 100).toFixed(1)}% ${t('care.likes')}`));
        info.append(st);
        a.append(th, info);
        grid.append(a);
      });
      body.append(grid);
    }
    renderStreak();
  }

  render();
  fetchVideos();
  onLangChange(render);
  return { onShow: fetchVideos };
}
