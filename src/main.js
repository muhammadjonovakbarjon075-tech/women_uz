import { Vision } from './vision.js';
import { Renderer } from './renderer.js';
import { FeatureMasks, BROW_SHAPES, BROW_TECHS } from './masks.js';
import { HandsFree } from './handsfree.js';
import { HandArt, SHELLAC, NAIL_DESIGNS, NAIL_SHAPES, HENNA_STYLES, HENNA_COLORS } from './handart.js';
import { initChat } from './chat.js';
import { initCare } from './care.js';
import { initBooking } from './booking.js';
import { renderHeroArt } from './hero-art.js';
import { t, tn, applyI18n, onLangChange, mountLangSwitch } from './i18n.js';
import { goldDust, parallax, cursorGlow, scanBeam, sparkleAt, stickyHeader } from './fx.js';
import {
  HAIR, LIPS, BROWS, hex2rgb, rgb2hex, kmeans, samplePixels, undertone, outfitHarmony, rgb2hsl,
} from './palette.js';

const $ = (s) => document.querySelector(s);
applyI18n();
mountLangSwitch(document.querySelector('.lang-switch'));

// ------------------------------------------------------------------ holat
const state = {
  mirror: true,
  split: -1,
  hair: { on: true, mode: 1, a: hex2rgb(HAIR[3].hex), b: hex2rgb(HAIR[5].hex), amount: 0.85, aName: HAIR[3], bName: HAIR[5] },
  lip: { on: false, color: hex2rgb(LIPS[2].hex), amount: 0.75, finish: 1, plump: 0 },
  brow: { on: false, color: hex2rgb(BROWS[1].hex), amount: 0.75, shape: 'natural', tech: 'powder' },
  nails: { on: false, color: SHELLAC[1].hex, design: 'mono', shape: 'almond', finish: 'gloss', always: false, name: SHELLAC[1].name },
  henna: { on: false, color: hex2rgb(HENNA_COLORS[1].hex), white: false, amount: 0.8, style: 'classic', name: HENNA_COLORS[1].name },
  stats: {
    hairMeanL: 0.22, hairMeanC: [0.25, 0.18, 0.14], hairTop: 0.05, hairBottom: 0.6, lipMeanL: 0.45,
    skin: [0.8, 0.62, 0.52], face: [0.5, 0.4, 0.15, 0.2], lipC: [0.5, 0.6], lipR: [0.05, 0.02],
  },
  tone: null,
};

// ------------------------------------------------------------------ obyektlar
const canvas = $('#view');
const stage = $('#stage');
let renderer;
try {
  renderer = new Renderer(canvas);
} catch (e) {
  $('#loadMsg').textContent = t('webgl.err');
  throw e;
}
const vision = new Vision();
const features = new FeatureMasks();
const handArt = new HandArt();
const needHands = () => state.nails.on || state.henna.on;
const video = document.createElement('video');
video.playsInline = true;
video.muted = true;
let photo = null;          // HTMLImageElement — surat rejimi
let source = null;         // video | photo
let visionReady = null;    // Promise
let last = null;           // oxirgi tahlil natijasi
let hairU8 = null;         // silliqlangan soch niqobi
let lastVideoTime = -1;
let photoDirty = false;

// ------------------------------------------------------------------ UI qurish
function swatch(container, list, onPick, selectedIndex) {
  container.innerHTML = '';
  container.previousElementSibling?.classList.contains('fam-chips') && container.previousElementSibling.remove();
  container.nextElementSibling?.classList.contains('sw-name') && container.nextElementSibling.remove();
  const nameEl = Object.assign(document.createElement('p'), { className: 'sw-name' });
  const showName = (item) => {
    nameEl.dataset.name = item?.name ?? '';
    nameEl.textContent = item ? tn(item.name) + (item.level && !/^#/.test(item.level) ? ` · ${tn(item.level)}` : '') : '';
  };
  const btns = list.map((item, i) => {
    const b = document.createElement('button');
    b.className = 'sw';
    b.style.background = item.hex;
    b.title = item.level ? `${tn(item.name)} · ${tn(item.level)}` : tn(item.name);
    b.setAttribute('aria-label', tn(item.name));
    b.dataset.name = item.name;
    if (item.fam) b.dataset.fam = item.fam;
    b.setAttribute('aria-pressed', String(i === selectedIndex));
    b.dataset.index = i;
    b.addEventListener('click', () => {
      container.querySelectorAll('.sw').forEach((x) => x.setAttribute('aria-pressed', 'false'));
      b.setAttribute('aria-pressed', 'true');
      showName(item);
      onPick(item, i);
    });
    container.appendChild(b);
    return b;
  });
  showName(list[selectedIndex]);
  container.after(nameEl);
  // Rang oilalari bo'yicha filtr: ko'p rang orasidan tez topish uchun
  const fams = [...new Set(list.map((x) => x.fam).filter(Boolean))];
  if (fams.length > 1) {
    const chips = document.createElement('div');
    chips.className = 'fam-chips';
    chips.setAttribute('role', 'radiogroup');
    for (const f of ['all', ...fams]) {
      const c = document.createElement('button');
      c.type = 'button';
      c.dataset.fam = f;
      c.setAttribute('role', 'radio');
      c.setAttribute('aria-checked', String(f === 'all'));
      c.textContent = t(`fam.${f}`);
      if (f !== 'all') c.append(Object.assign(document.createElement('small'), { textContent: String(list.filter((x) => x.fam === f).length) }));
      c.addEventListener('click', () => {
        chips.querySelectorAll('button').forEach((x) => x.setAttribute('aria-checked', String(x === c)));
        btns.forEach((b) => (b.hidden = f !== 'all' && b.dataset.fam !== f));
      });
      chips.appendChild(c);
    }
    container.before(chips);
  }
}

function seg(el, onPick) {
  el.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    el.querySelectorAll('button').forEach((x) => x.setAttribute('aria-checked', String(x === b)));
    onPick(b.dataset.v);
    photoDirty = true;
  });
}

function updateMaster() {
  const h = state.hair;
  const a = h.aName, b = h.bName;
  const tech = hairTech(h.mode);
  let txt = `${tech}: ${tn(a.name)} (${a.level ?? rgb2hex(h.a)})`;
  if (h.mode > 1) txt += ` → ${tn(b.name)} (${b.level ?? rgb2hex(h.b)})`;
  if (a.level && /^\d/.test(a.level) && parseFloat(a.level) >= 8) txt += `. ${t('master.blond')}`;
  $('#masterText').textContent = txt;
}

swatch($('#hairA'), HAIR, (it) => { state.hair.a = hex2rgb(it.hex); state.hair.aName = it; updateMaster(); photoDirty = true; }, 3);
swatch($('#hairB'), HAIR, (it) => { state.hair.b = hex2rgb(it.hex); state.hair.bName = it; updateMaster(); photoDirty = true; }, 5);
swatch($('#browColors'), BROWS, (it) => { state.brow.color = hex2rgb(it.hex); setOn('brow', true); }, 1);
swatch($('#lipColors'), LIPS, (it) => { state.lip.color = hex2rgb(it.hex); setOn('lip', true); }, 2);
swatch($('#nailColors'), SHELLAC, (it) => { state.nails.color = it.hex; state.nails.name = it.name; setOn('nails', true); }, 1);
swatch($('#hennaColors'), HENNA_COLORS, (it) => {
  state.henna.color = hex2rgb(it.hex); state.henna.white = it.mode === 1; state.henna.name = it.name; setOn('henna', true);
}, 1);

const hairTech = (mode) => ({ 1: t('tech.full'), 2: t('hair.ombre'), 3: t('hair.balayage'), 4: t('hair.babylights'), 5: t('hair.contour') }[mode]);

// Segment tugmalarini ma'lumotdan quramiz (yorliq o'zbekcha nom bo'yicha tarjima qilinadi)
function buildSeg(container, entries, selected) {
  container.innerHTML = '';
  for (const [v, label] of entries) {
    const b = document.createElement('button');
    b.dataset.v = v;
    b.dataset.name = label;
    b.setAttribute('role', 'radio');
    b.setAttribute('aria-checked', String(v === selected));
    b.textContent = tn(label);
    container.appendChild(b);
  }
}
buildSeg($('#nailDesign'), Object.entries(NAIL_DESIGNS), 'mono');
buildSeg($('#nailShape'), Object.entries(NAIL_SHAPES).map(([k, v]) => [k, v.label]), 'almond');
buildSeg($('#hennaStyle'), Object.entries(HENNA_STYLES), 'classic');
buildSeg($('#browShape'), Object.entries(BROW_SHAPES), 'natural');
buildSeg($('#browTech'), Object.entries(BROW_TECHS), 'powder');

seg($('#hairMode'), (v) => {
  state.hair.mode = +v;
  $('#hairBWrap').hidden = v === '1';
  $('#hairALabel').dataset.i18n = v === '1' ? 'hair.base' : 'hair.root';
  $('#hairALabel').textContent = t($('#hairALabel').dataset.i18n);
  updateMaster();
});
seg($('#browShape'), (v) => { state.brow.shape = v; setOn('brow', true); });
seg($('#browTech'), (v) => { state.brow.tech = v; setOn('brow', true); });
seg($('#lipPlump'), (v) => { state.lip.plump = +v; photoDirty = true; });
seg($('#lipFinish'), (v) => { state.lip.finish = +v; setOn('lip', true); });
seg($('#nailDesign'), (v) => { state.nails.design = v; setOn('nails', true); });
seg($('#nailShape'), (v) => { state.nails.shape = v; setOn('nails', true); });
seg($('#nailFinish'), (v) => { state.nails.finish = v; setOn('nails', true); });
seg($('#hennaStyle'), (v) => { state.henna.style = v; setOn('henna', true); });
$('#nailsAlways').addEventListener('change', (e) => { state.nails.always = e.target.checked; photoDirty = true; });

function setOn(kind, on) {
  state[kind].on = on;
  $(`#${kind}On`).checked = on;
  photoDirty = true;
  if (last) updateHandTip(last);
  else if (!needHands()) $('#handTip').hidden = true;
}
['hair', 'brow', 'lip', 'nails', 'henna'].forEach((k) => $(`#${k}On`).addEventListener('change', (e) => setOn(k, e.target.checked)));

const slider = (id, fn) => $(id).addEventListener('input', (e) => { fn(e.target.value / 100); photoDirty = true; });
slider('#hairAmt', (v) => (state.hair.amount = v));
slider('#browAmt', (v) => (state.brow.amount = v));
slider('#lipAmt', (v) => (state.lip.amount = v));
slider('#hennaAmt', (v) => (state.henna.amount = v));
$('#hairCustom').addEventListener('input', (e) => {
  state.hair.a = hex2rgb(e.target.value);
  state.hair.aName = { name: 'Maxsus rang', level: e.target.value.toUpperCase() };
  $('#hairA').querySelectorAll('.sw').forEach((x) => x.setAttribute('aria-pressed', 'false'));
  setOn('hair', true);
  updateMaster();
});

// Tayyor obrazlar (nom bo'yicha — ro'yxatga yangi rang qo'shilsa ham buzilmaydi)
const byName = (list, name) => Math.max(0, list.findIndex((x) => x.name === name));
const LOOKS = [
  ['look.daily', 'Kashtan', 'Nude', 'Taupe', 'natural', 1],
  ['look.natural', 'Sutli kofe', 'Pushti nude', 'Kul jigarrang', 'natural', 0],
  ['look.office', 'Kakao', 'Changli atirgul', 'Qora qahva', 'soft', 1],
  ['look.bride', 'Achchiq shokolad', 'Choy atirgul', 'Qora qahva', 'soft', 2],
  ['look.nikoh', 'Ko\'mir qora', 'Rubin', 'Grafit', 'arch', 1],
  ['look.evening', 'Anor', 'Gilos', 'Grafit', 'arch', 0],
  ['look.redCarpet', 'Qora-ko\'kish', 'Klassik qizil', 'Qora', 'arch', 0],
  ['look.party', 'Atirgul pushti', 'Fuksiya', 'Qahva', 'fox', 2],
  ['look.korean', 'Kul qahva', 'Losos', 'Kulrang qahva', 'straight', 2],
  ['look.glam', 'Karamel blond', 'Bej nude', 'Asal', 'soft', 2],
  ['look.blondGlow', 'Oltin blond', 'Shaftoli', 'Asal blond', 'natural', 1],
  ['look.copper', 'Olovrang', 'Terrakota', 'Mis', 'natural', 0],
  ['look.autumn', 'Dolchin', 'Marsala', 'Shokolad', 'natural', 0],
  ['look.summer', 'Bug\'doy', 'Marjon', 'Och taupe', 'soft', 2],
  ['look.berry', 'Burgundiya', 'Maymunjon', 'Qora qahva', 'bold', 1],
].map(([key, h, l, b, shape, finish]) => ({ key, hair: byName(HAIR, h), lip: byName(LIPS, l), brow: byName(BROWS, b), shape, finish }));
LOOKS.forEach((L) => {
  const b = document.createElement('button');
  b.className = 'look';
  b.innerHTML = `<i><b style="background:${HAIR[L.hair].hex}"></b><b style="background:${LIPS[L.lip].hex}"></b><b style="background:${BROWS[L.brow].hex}"></b></i>`;
  const label = document.createElement('span');
  label.dataset.i18n = L.key;
  label.textContent = t(L.key);
  b.append(label);
  b.addEventListener('click', () => {
    state.hair.mode = 1; state.hair.a = hex2rgb(HAIR[L.hair].hex); state.hair.aName = HAIR[L.hair];
    state.lip.color = hex2rgb(LIPS[L.lip].hex); state.lip.finish = L.finish;
    state.brow.color = hex2rgb(BROWS[L.brow].hex); state.brow.shape = L.shape;
    setOn('hair', true); setOn('lip', true); setOn('brow', true);
    syncControls(L);
    toast(t('look.applied', { name: t(L.key) }));
    sparkleAt(b);
  });
  $('#looks').appendChild(b);
});
function syncControls(L) {
  const press = (sel, i) => {
    const box = $(sel);
    box.querySelectorAll('.sw').forEach((x, j) => x.setAttribute('aria-pressed', String(j === i)));
    // filtr tanlangan rangni yashirib qo'ymasin
    box.previousElementSibling?.querySelector('[data-fam="all"]')?.click();
    const nm = box.nextElementSibling;
    if (nm?.classList.contains('sw-name')) { const it = box.querySelectorAll('.sw')[i]; nm.dataset.name = it.dataset.name; nm.textContent = tn(it.dataset.name); }
  };
  press('#hairA', L.hair); press('#lipColors', L.lip); press('#browColors', L.brow);
  const check = (sel, v) => $(sel).querySelectorAll('button').forEach((x) => x.setAttribute('aria-checked', String(x.dataset.v === String(v))));
  check('#hairMode', 1); check('#lipFinish', L.finish); check('#browShape', L.shape);
  $('#hairBWrap').hidden = true;
  updateMaster();
}

// Tablar
document.querySelectorAll('.tab').forEach((tabBtn) => tabBtn.addEventListener('click', () => {
  document.querySelectorAll('.tab').forEach((x) => x.setAttribute('aria-selected', String(x === tabBtn)));
  document.querySelectorAll('.pane').forEach((p) => (p.hidden = p.dataset.pane !== tabBtn.dataset.tab));
}));
updateMaster();

// ------------------------------------------------------------------ toast / flash
let toastT;
function toast(msg) {
  const el = $('#toast');
  el.textContent = msg;
  el.classList.add('on');
  clearTimeout(toastT);
  toastT = setTimeout(() => el.classList.remove('on'), 1800);
}

// ------------------------------------------------------------------ manbalar
function initVision() {
  visionReady ??= vision.init((key) => ($('#loadMsg').textContent = t(key))).catch((e) => {
    console.error(e);
    $('#loadMsg').textContent = t('ai.fail');
    visionReady = null;
    throw e;
  });
  return visionReady;
}

async function startCamera() {
  try {
    $('#loadMsg').textContent = t('cam.asking');
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 720 } },
      audio: false,
    });
    video.srcObject = stream;
    await video.play();
  } catch (e) {
    console.error(e);
    $('#loadMsg').textContent = t(e.name === 'NotAllowedError' ? 'cam.denied' : 'cam.fail');
    return;
  }
  await initVision();
  await vision.setMode('VIDEO');
  photo = null;
  source = video;
  state.mirror = true;
  hairU8 = null;
  goLive();
}

// Katta suratni (masalan 48 MP) 2048 px gacha kichraytiramiz: tezroq ishlaydi va telefon
// videokartasining tekstura chegarasidan oshib ketib qora ekran bo'lib qolmaydi.
const MAX_PHOTO = 2048;
async function decodePhoto(file) {
  let img = new Image();
  img.src = URL.createObjectURL(file);
  await img.decode();
  const k = MAX_PHOTO / Math.max(img.naturalWidth, img.naturalHeight);
  if (k >= 1) return img;
  const c = document.createElement('canvas');
  c.width = Math.round(img.naturalWidth * k);
  c.height = Math.round(img.naturalHeight * k);
  const cx = c.getContext('2d');
  cx.imageSmoothingQuality = 'high';
  cx.drawImage(img, 0, 0, c.width, c.height);
  URL.revokeObjectURL(img.src);
  const blob = await new Promise((r) => c.toBlob(r, 'image/jpeg', 0.94));
  img = new Image();
  img.src = URL.createObjectURL(blob);
  await img.decode();
  return img;
}

async function loadPhoto(file) {
  if (!file) return;
  if (!file.type.startsWith('image/')) { toast(t('photo.fail')); return; }
  const img = await decodePhoto(file);
  await initVision();
  await vision.setMode('IMAGE');
  if (photo?.src?.startsWith('blob:')) URL.revokeObjectURL(photo.src); // eski surat xotirasini bo'shatamiz
  if (video.srcObject) { video.srcObject.getTracks().forEach((tr) => tr.stop()); video.srcObject = null; }
  photo = img;
  source = img;
  state.mirror = false;
  hairU8 = null;
  photoDirty = true;
  analyzeFrame(performance.now());
  goLive();
}

function goLive() {
  if (!stage.classList.contains('live') || source === photo) scanBeam(stage);
  stage.classList.add('live');
  document.body.classList.add('is-live');
  ['#btnSource', '#btnCompare', '#btnHands', '#btnShot', '#btnOutfit', '#btnShare'].forEach((s) => ($(s).disabled = false));
  setSourceLabel();
}

function setSourceLabel() {
  const key = source === video && video.srcObject ? 'tool.cameraOff' : 'tool.camera';
  $('#btnSource').dataset.i18n = key;
  $('#btnSource').textContent = t(key);
}
$('#btnCamera').addEventListener('click', startCamera);
$('#btnSource').addEventListener('click', () => {
  if (source === video) {
    video.srcObject?.getTracks().forEach((tr) => tr.stop());
    video.srcObject = null;
    source = null;
    stage.classList.remove('live');
    document.body.classList.remove('is-live');
    $('#loadMsg').textContent = '';
    setSourceLabel();
  } else startCamera();
});
$('#photoInput').addEventListener('change', (e) => loadPhoto(e.target.files[0]).catch((err) => {
  console.error(err);
  toast(t('photo.fail'));
}));

// ------------------------------------------------------------------ tahlil
// Kamera kadri "muzlatiladi": AI aynan shu kadrni tahlil qiladi va lak/rang aynan shu kadr ustiga chiziladi.
// Aks holda sekin qurilmada tahlil paytida video oldinga ketib, effekt joyidan siljiydi.
const frameCanvas = document.createElement('canvas');
const frameCtx = frameCanvas.getContext('2d');
function grabFrame() {
  const W = video.videoWidth, H = video.videoHeight;
  if (frameCanvas.width !== W || frameCanvas.height !== H) { frameCanvas.width = W; frameCanvas.height = H; }
  frameCtx.drawImage(video, 0, 0, W, H);
  return frameCanvas;
}
const sampler = document.createElement('canvas');
const sctx = sampler.getContext('2d', { willReadFrequently: true });
let lastStats = 0;

function analyzeFrame(now, frame = source) {
  const r = vision.analyze(frame, now, { withHands: needHands() });
  last = r;
  r.handsChecked = needHands();
  const W = source.videoWidth || source.naturalWidth;
  const H = source.videoHeight || source.naturalHeight;

  // Soch niqobi: vaqt bo'yicha silliqlash (miltillamasin) + chegaralar
  if (r.hair) {
    const n = r.hair.length;
    if (!hairU8 || hairU8.length !== n) hairU8 = new Uint8Array(n);
    const k = source === video ? 0.55 : 1;
    let top = -1, bottom = -1;
    for (let i = 0; i < n; i++) {
      const v = r.hair[i] * 255;
      hairU8[i] = hairU8[i] * (1 - k) + v * k;
    }
    for (let y = 0; y < r.maskH; y++) {
      let cnt = 0;
      for (let x = 0; x < r.maskW; x++) if (hairU8[y * r.maskW + x] > 140) cnt++;
      if (cnt > 2) { if (top < 0) top = y; bottom = y; }
    }
    if (top >= 0) {
      const ema = (a, b) => (source === video ? a * 0.8 + b * 0.2 : b);
      state.stats.hairTop = ema(state.stats.hairTop, top / r.maskH);
      state.stats.hairBottom = ema(state.stats.hairBottom, (bottom + 1) / r.maskH);
    }
    renderer.uploadHair(hairU8, r.maskW, r.maskH);
  }

  // Lab / qosh / xina niqoblari va tirnoq qatlami
  r.hands = handArt.stabilize(r.hands, source === video ? 0.45 : 1);
  drawOverlays(r, W, H);

  if (now - lastStats > 350 || source === photo) {
    lastStats = now;
    computeStats(r, W, H, frame);
  }
  if (source === video) hands.update(r.blendshapes, now);
}

// Qo'l bo'yicha maslahat: qo'l yo'q — "ko'rsating"; qo'l bor, lekin tirnoq chizib bo'lmaydi — "barmoqlarni yoying"
function updateHandTip(r) {
  const tip = $('#handTip');
  if (!needHands() || !source) { tip.hidden = true; return; }
  const key = !r.hands?.length ? 'hand.tip' : state.nails.on && !r.nailsDrawn ? 'hand.spread' : null;
  tip.hidden = !key;
  if (key) { tip.dataset.i18n = key; tip.textContent = t(key); }
}

function drawOverlays(r, W, H) {
  const fw = 960, fh = Math.round((fw * H) / W);
  features.resize(fw, fh);
  features.draw(r.landmarks, { browShape: state.brow.shape, browTech: state.brow.tech });
  faceGeometry(r.landmarks);
  handArt.drawHenna(features.ctx, r.hands, state.henna);
  renderer.uploadFeatures(features.canvas);
  if (state.nails.on) {
    handArt.resize(fw, fh);
    r.nailsDrawn = handArt.drawNails(r.hands, state.nails);
    renderer.uploadNails(handArt.canvas);
  }
  updateHandTip(r);
}

// Lab markazi/o'lchami (lab hajmi uchun) va yuz chegarasi (yuz atrofidagi tolalar uchun) — har kadrda
function faceGeometry(lm) {
  if (!lm) return;
  const st = state.stats;
  const k = source === video ? 0.5 : 1;   // videoda biroz silliqlaymiz — titramasin
  const ema = (a, b) => a + (b - a) * k;
  const l = lm[61], r = lm[291], up = lm[0], lo = lm[17];
  st.lipC = [ema(st.lipC[0], (l.x + r.x) / 2), ema(st.lipC[1], (up.y + lo.y) / 2)];
  st.lipR = [ema(st.lipR[0], Math.abs(r.x - l.x) / 2), ema(st.lipR[1], Math.abs(lo.y - up.y) / 2)];
  const a = lm[234], b = lm[454], top = lm[10];
  st.face = [ema(st.face[0], (a.x + b.x) / 2), ema(st.face[1], (a.y + b.y) / 2), ema(st.face[2], Math.abs(b.x - a.x) / 2), ema(st.face[3], top.y)];
}

// Rang statistikasi: soch o'rtacha yorug'ligi va rangi, lab yorug'ligi, teri rangi va ohangi
function computeStats(r, W, H, frame = source) {
  if (!r.hair) return;
  const sw = 96, sh = Math.round((96 * H) / W);
  sampler.width = sw; sampler.height = sh;
  sctx.drawImage(frame, 0, 0, sw, sh);
  const d = sctx.getImageData(0, 0, sw, sh).data;
  let hl = 0, hn = 0, hr = 0, hg = 0, hb = 0, sr = 0, sg = 0, sb = 0, sn = 0;
  for (let y = 0; y < sh; y++) {
    const my = Math.floor((y / sh) * r.maskH);
    for (let x = 0; x < sw; x++) {
      const mi = my * r.maskW + Math.floor((x / sw) * r.maskW);
      const i = (y * sw + x) * 4;
      const R = d[i] / 255, G = d[i + 1] / 255, B = d[i + 2] / 255;
      if (r.hair[mi] > 0.75) { hl += (Math.max(R, G, B) + Math.min(R, G, B)) / 2; hr += R; hg += G; hb += B; hn++; }
      if (r.skin[mi] > 0.85) { sr += R; sg += G; sb += B; sn++; }
    }
  }
  if (hn > 20) { state.stats.hairMeanL = hl / hn; state.stats.hairMeanC = [hr / hn, hg / hn, hb / hn]; }
  if (sn > 30) {
    state.stats.skin = [sr / sn, sg / sn, sb / sn];
    const tone = undertone([sr / sn, sg / sn, sb / sn]);
    if (tone !== state.tone) { state.tone = tone; showTone(tone); }
  }
  if (r.landmarks) {
    let ll = 0, ln = 0;
    for (const idx of [13, 14, 0, 17, 37, 267, 84, 314, 82, 312, 87, 317]) {
      const p = r.landmarks[idx];
      const x = Math.min(sw - 1, Math.floor(p.x * sw)), y = Math.min(sh - 1, Math.floor(p.y * sh));
      const i = (y * sw + x) * 4;
      const R = d[i] / 255, G = d[i + 1] / 255, B = d[i + 2] / 255;
      ll += (Math.max(R, G, B) + Math.min(R, G, B)) / 2; ln++;
    }
    state.stats.lipMeanL = ll / ln;
  }
}

function showTone(tone) {
  const chip = $('#undertone');
  chip.hidden = false;
  chip.dataset.i18n = `tone.${tone}`;
  chip.textContent = t(`tone.${tone}`);
  chip.dataset.i18nTitle = 'tone.title';
  chip.title = t('tone.title');
  const mark = (sel, list) => $(sel).querySelectorAll('.sw').forEach((b, i) => {
    b.querySelector('.rec')?.remove();
    if (list[i].tone !== tone) return;
    const dot = document.createElement('span');
    dot.className = 'rec';
    dot.title = t('tone.rec');
    b.appendChild(dot);
  });
  mark('#hairA', HAIR);
  mark('#lipColors', LIPS);
}

// ------------------------------------------------------------------ asosiy sikl
let frames = 0, fpsT = performance.now();
let lastAnalyze = 0, aiCost = 16, aiGap = 0;
const mirrorView = $('#view-mirror');
function loop(now) {
  requestAnimationFrame(loop);
  // Boshqa bo'limda turganda AI'ni ishlatmaymiz — batareya va protsessorni tejaymiz
  if (!source || !vision.face || mirrorView.hidden) return;
  const W = source.videoWidth || source.naturalWidth;
  const H = source.videoHeight || source.naturalHeight;
  if (!W || !H) return;

  let frame = source;
  if (source === video) {
    if (video.readyState < 2 || video.currentTime === lastVideoTime) return;
    // Kuchsiz telefonda AI har kadrni ulgurmaydi: tahlillar orasida tugmalar va sahifa uchun
    // vaqt qoldiramiz — ekran "qotib" qolmaydi, effekt esa kadrga aniq yopishib turadi.
    if (now - lastAnalyze < aiGap) return;
    lastVideoTime = video.currentTime;
    frame = grabFrame();
    const t0 = performance.now();
    analyzeFrame(now, frame);
    const cost = performance.now() - t0;
    aiCost = aiCost * 0.9 + cost * 0.1;
    aiGap = aiCost > 34 ? Math.min(90, aiCost * 0.7) : 0;
    lastAnalyze = now;
  } else {
    if (!photoDirty) return;
    // Surat rejimida niqoblarni faqat qosh shakli o'zgarganda qayta chizamiz
    if (last) {
      if (needHands() && !last.handsChecked) {
        // Surat rejimida qo'l modeli kerak bo'lib qolsa — bir marta qayta tahlil
        last = vision.analyze(source, now, { withHands: true });
        last.handsChecked = true;
      }
      drawOverlays(last, W, H);
    }
    photoDirty = false;
  }

  const scale = Math.min(1, 1600 / Math.max(W, H));
  const cw = Math.round(W * scale), ch = Math.round(H * scale);
  if (canvas.width !== cw || canvas.height !== ch) { renderer.resize(cw, ch); fitCanvas(); placeKnob(); }
  renderer.uploadFrame(frame);
  renderer.draw({
    ...state,
    hair: { ...state.hair, mode: state.hair.on ? state.hair.mode : 0 },
  });

  frames++;
  if (now - fpsT > 1000) {
    $('#fps').textContent = source === video ? `${frames} fps` : '';
    frames = 0; fpsT = now;
  }
}
requestAnimationFrame(loop);

// Kanvasni sahnaga "contain" tarzida moslash (kichik suratlar ham to'liq ko'rinsin)
function fitCanvas() {
  const r = stage.getBoundingClientRect();
  if (!r.width || !r.height) return;
  const k = Math.min(r.width / canvas.width, r.height / canvas.height);
  canvas.style.width = `${Math.floor(canvas.width * k)}px`;
  canvas.style.height = `${Math.floor(canvas.height * k)}px`;
}
new ResizeObserver(() => { fitCanvas(); placeKnob(); }).observe(stage);

// ------------------------------------------------------------------ oldin / keyin
// "Oldin / keyin" tutqichi va yorliqlari (kanvas ustida)
const knob = Object.assign(document.createElement('div'), { className: 'split-knob', hidden: true });
const tagBefore = Object.assign(document.createElement('div'), { className: 'split-tag', hidden: true });
const tagAfter = Object.assign(document.createElement('div'), { className: 'split-tag', hidden: true });
tagBefore.dataset.i18n = 'split.before';
tagAfter.dataset.i18n = 'split.after';
stage.append(knob, tagBefore, tagAfter);
function placeKnob() {
  const on = state.split >= 0;
  [knob, tagBefore, tagAfter].forEach((e) => (e.hidden = !on));
  if (!on) return;
  const cr = canvas.getBoundingClientRect(), sr = stage.getBoundingClientRect();
  const x = cr.left - sr.left + cr.width * state.split;
  knob.style.left = `${x}px`;
  knob.style.top = `${cr.top - sr.top + cr.height / 2}px`;
  tagBefore.textContent = t('split.before');
  tagAfter.textContent = t('split.after');
  tagBefore.style.left = `${cr.left - sr.left + 12}px`;
  tagAfter.style.right = `${sr.right - cr.right + 12}px`;
}
function setCompare(on) {
  state.split = on ? 0.5 : -1;
  $('#btnCompare').setAttribute('aria-pressed', String(on));
  stage.classList.toggle('comparing', on);
  photoDirty = true;
  placeKnob();
}
$('#btnCompare').addEventListener('click', () => setCompare(state.split < 0));
let dragging = false;
canvas.addEventListener('pointerdown', (e) => { if (state.split >= 0) { dragging = true; canvas.setPointerCapture(e.pointerId); moveSplit(e); } });
canvas.addEventListener('pointermove', (e) => dragging && moveSplit(e));
canvas.addEventListener('pointerup', () => (dragging = false));
function moveSplit(e) {
  const r = canvas.getBoundingClientRect();
  state.split = Math.min(1, Math.max(0, (e.clientX - r.left) / r.width));
  photoDirty = true;
  placeKnob();
}

// ------------------------------------------------------------------ surat olish
function snapshot() {
  $('#flash').classList.remove('on');
  void $('#flash').offsetWidth;
  $('#flash').classList.add('on');
  canvas.toBlob((blob) => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `mirra-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-')}.png`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }, 'image/png');
  toast(t('shot.saved'));
  sparkleAt($('#btnShot'));
}
$('#btnShot').addEventListener('click', snapshot);

// ------------------------------------------------------------------ qo'lsiz boshqaruv
const hands = new HandsFree({
  onNext() {
    // Faol tabdagi keyingi rang
    const tab = document.querySelector('.tab[aria-selected="true"]').dataset.tab;
    const id = { hair: '#hairA', brow: '#browColors', lip: '#lipColors', nails: '#nailColors' }[tab] ?? '#hairA';
    const sws = [...$(id).querySelectorAll('.sw')];
    const cur = sws.findIndex((b) => b.getAttribute('aria-pressed') === 'true');
    const next = sws[(cur + 1) % sws.length];
    next.click();
    toast(`→ ${next.getAttribute('aria-label')}`);
  },
  onToggleCompare() {
    setCompare(state.split < 0);
    toast(t(state.split < 0 ? 'compare.new' : 'compare.ba'));
  },
  onSmileProgress(p) {
    const ring = $('#smileRing');
    ring.hidden = p <= 0;
    ring.querySelector('circle').style.strokeDashoffset = String(107 * (1 - p));
  },
  onSmile: snapshot,
});
$('#btnHands').addEventListener('click', () => {
  hands.enabled = !hands.enabled;
  $('#btnHands').setAttribute('aria-pressed', String(hands.enabled));
  $('#handsHint').hidden = !hands.enabled;
  if (hands.enabled && source !== video) toast(t('hands.cameraOnly'));
});

// ------------------------------------------------------------------ ILHOM PIPETKASI
$('#museInput').addEventListener('change', async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const img = $('#museImg');
  if (img.src.startsWith('blob:')) URL.revokeObjectURL(img.src);
  img.src = URL.createObjectURL(file);
  await img.decode();
  $('#musePreview').hidden = false;
  lastPalette = kmeans(samplePixels(img, 120), 6);
  renderMusePalette(lastPalette);
});

let lastPalette = null;
function renderMusePalette(palette) {
  const box = $('#musePalette');
  box.innerHTML = '';
  palette.forEach(({ rgb, weight }) => {
    const hex = rgb2hex(rgb);
    const row = document.createElement('div');
    row.className = 'muse-chip';
    const dot = document.createElement('span');
    dot.className = 'dot';
    dot.style.background = hex;
    const code = document.createElement('code');
    code.textContent = `${hex.toUpperCase()} · ${Math.round(weight * 100)}%`;
    const toHair = document.createElement('button');
    toHair.className = 'mini';
    toHair.textContent = t('muse.toHair');
    toHair.onclick = () => {
      state.hair.a = rgb; state.hair.aName = { name: 'Ilhom rangi', level: hex.toUpperCase() };
      setOn('hair', true); updateMaster(); toast(t('applied.hair'));
    };
    const toLip = document.createElement('button');
    toLip.className = 'mini';
    toLip.textContent = t('muse.toLip');
    toLip.onclick = () => { state.lip.color = rgb; setOn('lip', true); toast(t('applied.lip')); };
    const toNail = document.createElement('button');
    toNail.className = 'mini';
    toNail.textContent = t('muse.toNail');
    toNail.onclick = () => { state.nails.color = hex; state.nails.name = hex.toUpperCase(); setOn('nails', true); toast(t('applied.nail')); };
    row.append(dot, code, toHair, toLip, toNail);
    box.appendChild(row);
  });
}

// ------------------------------------------------------------------ LIBOS GARMONIYASI
let lastOutfit = null; // { main, h, neutral } | 'none'
$('#btnOutfit').addEventListener('click', () => {
  if (!last?.clothes || !source) return toast(t('outfit.needSource'));
  const W = source.videoWidth || source.naturalWidth, H = source.videoHeight || source.naturalHeight;
  const sw = 96, sh = Math.round((96 * H) / W);
  sampler.width = sw; sampler.height = sh;
  sctx.drawImage(source, 0, 0, sw, sh);
  const d = sctx.getImageData(0, 0, sw, sh).data;
  const px = [];
  for (let y = 0; y < sh; y++) for (let x = 0; x < sw; x++) {
    const mi = Math.floor((y / sh) * last.maskH) * last.maskW + Math.floor((x / sw) * last.maskW);
    if (last.clothes[mi] > 0.8) { const i = (y * sw + x) * 4; px.push([d[i] / 255, d[i + 1] / 255, d[i + 2] / 255]); }
  }
  if (px.length < 40) { lastOutfit = 'none'; renderOutfit(); return; }
  const main = kmeans(px, 3)[0].rgb;
  lastOutfit = { main, h: outfitHarmony(main), neutral: rgb2hsl(main)[1] < 0.18 };
  renderOutfit();
});

function renderOutfit() {
  if (!lastOutfit) return;
  const out = $('#outfitResult');
  out.hidden = false;
  out.innerHTML = '';
  if (lastOutfit === 'none') { out.textContent = t('outfit.notVisible'); return; }
  const { main, h, neutral } = lastOutfit;
  const row = (rgb, text) => {
    const r = document.createElement('div');
    r.className = 'row';
    const dot = document.createElement('span');
    dot.className = 'dot';
    dot.style.background = rgb2hex(rgb);
    const label = document.createElement('span');
    label.textContent = text;
    r.append(dot, label);
    out.appendChild(r);
  };
  row(main, t(neutral ? 'outfit.neutral' : 'outfit.main'));
  row(h.lip, t('outfit.lip'));
  row(h.hair, t('outfit.hair'));
  row(h.accent, t('outfit.accent'));
  const apply = document.createElement('button');
  apply.className = 'btn gold wide';
  apply.textContent = t('outfit.apply');
  apply.onclick = () => {
    state.lip.color = h.lip; setOn('lip', true);
    state.hair.mode = 2; state.hair.a = h.hair; state.hair.b = h.accent;
    state.hair.aName = { name: 'Libosga mos ton', level: rgb2hex(h.hair).toUpperCase() };
    state.hair.bName = { name: 'Aksent', level: rgb2hex(h.accent).toUpperCase() };
    $('#hairMode').querySelectorAll('button').forEach((x) => x.setAttribute('aria-checked', String(x.dataset.v === '2')));
    $('#hairBWrap').hidden = false;
    setOn('hair', true); updateMaster();
    toast(t('outfit.applied'));
    sparkleAt(apply);
  };
  out.appendChild(apply);
}

// ------------------------------------------------------------------ OBRAZ RETSEPTI (chat uchun)
const LIP_FINISH = ['lip.matte', 'lip.satin', 'lip.gloss'];

function lookItems() {
  const items = [];
  const h = state.hair;
  if (h.on) {
    let v = `${hairTech(h.mode)} · ${tn(h.aName.name)}${h.aName.level ? ` (${h.aName.level})` : ''}`;
    if (h.mode > 1) v += ` → ${tn(h.bName.name)}`;
    items.push({ label: t('item.hair'), value: v, color: rgb2hex(h.a) });
  }
  if (state.brow.on) items.push({ label: t('item.brow'), value: `${tn(BROW_SHAPES[state.brow.shape])} · ${tn(BROW_TECHS[state.brow.tech])}`, color: rgb2hex(state.brow.color) });
  if (state.lip.on) items.push({ label: t('item.lip'), value: `${t(LIP_FINISH[state.lip.finish])} · ${rgb2hex(state.lip.color).toUpperCase()}`, color: rgb2hex(state.lip.color) });
  if (state.nails.on) items.push({ label: t('item.nails'), value: `${tn(state.nails.name)} · ${tn(NAIL_DESIGNS[state.nails.design])} · ${tn(NAIL_SHAPES[state.nails.shape].label)}`, color: state.nails.color });
  if (state.henna.on) items.push({ label: t('item.henna'), value: `${tn(HENNA_STYLES[state.henna.style])} · ${tn(state.henna.name)}`, color: rgb2hex(state.henna.color) });
  return items;
}

async function getLook() {
  if (!source) return null;
  const items = lookItems();
  if (!items.length) return null;
  // Suratni kichraytirib JPEG qilamiz — chatda tez yuklanadi
  const max = 1280, s = Math.min(1, max / Math.max(canvas.width, canvas.height));
  const c = document.createElement('canvas');
  c.width = Math.round(canvas.width * s);
  c.height = Math.round(canvas.height * s);
  c.getContext('2d').drawImage(canvas, 0, 0, c.width, c.height);
  const blob = await new Promise((r) => c.toBlob(r, 'image/jpeg', 0.9));
  return { blob, items };
}

// ------------------------------------------------------------------ BO'LIMLAR (Ko'zgu / Parvarish / Chat)
const chat = initChat({ getLook, toast: (m) => toast(m), showChat: () => showView('chat') });
const care = initCare();

// Fason nomi (portfolio va jadval uchun) — ko'zgudagi tugmalar bilan bir xil yorliqlar
const HAIR_MODES = ['full', 'ombre', 'balayage', 'babylights', 'contour'];
const LIP_KEYS = ['matte', 'satin', 'gloss'];
function styleLabel(cat, key) {
  if (cat === 'hair') return t(`hair.${key}`);
  if (cat === 'brow') return tn(BROW_SHAPES[key] ?? BROW_TECHS[key] ?? key);
  if (cat === 'lip') return key === 'plump' ? t('lip.plumpShort') : t(`lip.${key}`);
  if (cat === 'nails') return tn(NAIL_DESIGNS[key] ?? key);
  if (cat === 'henna') return tn(HENNA_STYLES[key] ?? key);
  return key;
}
const booking = initBooking({ toast: (m) => toast(m), showView: (v) => showView(v), styleLabel });

// Har bir bo'lim ostida — tanlangan fason bo'yicha ustalarning haqiqiy ishlari
function updateWorks() {
  const W = (cat) => document.querySelector(`.works[data-cat="${cat}"]`);
  const pane = document.querySelector('.tab[aria-selected="true"]')?.dataset.tab;
  if (pane === 'hair') booking.renderWorks(W('hair'), 'hair', [HAIR_MODES[state.hair.mode - 1]]);
  if (pane === 'brow') booking.renderWorks(W('brow'), 'brow', [state.brow.shape, state.brow.tech]);
  if (pane === 'lip') booking.renderWorks(W('lip'), 'lip', [LIP_KEYS[state.lip.finish], state.lip.plump ? 'plump' : null]);
  if (pane === 'nails') {
    if (state.henna.on) booking.renderWorks(W('nails'), 'henna', [state.henna.style]);
    else booking.renderWorks(W('nails'), 'nails', [state.nails.design]);
  }
}
document.addEventListener('click', (e) => { if (e.target.closest('.seg, .tab, .switch, input[type=checkbox]')) requestAnimationFrame(updateWorks); });
document.addEventListener('change', (e) => { if (e.target.matches('input[type=checkbox]')) requestAnimationFrame(updateWorks); });
updateWorks();

function showView(name) {
  const apply = () => {
    document.querySelectorAll('.view-btn').forEach((b) => {
      if (b.dataset.view === name) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current');
    });
    ['mirror', 'booking', 'care', 'chat'].forEach((v) => ($(`#view-${v}`).hidden = v !== name));
    $('#toast').classList.remove('on');
    // Toast har doim ko'rinadigan joyda bo'lsin
    (name === 'mirror' ? stage : document.body).appendChild($('#toast'));
    $('#toast').classList.toggle('floating', name !== 'mirror');
  };
  if (document.startViewTransition && !matchMedia('(prefers-reduced-motion: reduce)').matches) { const vt = document.startViewTransition(apply); vt.ready?.catch(() => {}); vt.finished?.catch(() => {}); vt.updateCallbackDone?.catch(() => {}); }
  else apply();
  if (name === 'chat') chat.onShow();
  if (name === 'care') care.onShow();
  if (name === 'booking') booking.onShow();
  const target = name === 'mirror' ? '' : `#${name}`;
  if (location.hash !== target) try { history.replaceState(null, '', target || location.pathname); } catch {}
}
document.querySelectorAll('.view-btn').forEach((b) => b.addEventListener('click', () => showView(b.dataset.view)));
const viewFromHash = () => (['booking', 'care', 'chat'].includes(location.hash.slice(1)) ? location.hash.slice(1) : 'mirror');
if (viewFromHash() !== 'mirror') showView(viewFromHash());
addEventListener('hashchange', () => showView(viewFromHash()));

$('#btnShare').addEventListener('click', async () => {
  if (!lookItems().length) return toast(t('share.needLook'));
  const r = await chat.shareLook();
  if (r === 'login') showView('chat');
});

renderHeroArt();
goldDust($('#intro'));
parallax($('#intro'), [...document.querySelectorAll('.ph')]);
cursorGlow('.habit, .mask, .video, .kpi, .master-card, .look');
stickyHeader($('.top'));
// Mobil: yopishqoq tablar yuqori menyudan pastda tursin
new ResizeObserver(([e]) => document.documentElement.style.setProperty('--top-h', `${Math.round(e.target.getBoundingClientRect().height)}px`)).observe($('.top'));

// Til almashganda: ma'lumotdan qurilgan elementlarni qayta yozamiz
const ALL_COLORS = [...HAIR, ...LIPS, ...BROWS, ...SHELLAC, ...HENNA_COLORS];
onLangChange(() => {
  requestAnimationFrame(updateWorks);
  document.querySelectorAll('.sw[data-name]').forEach((b) => {
    const nm = tn(b.dataset.name);
    b.setAttribute('aria-label', nm);
    const it = ALL_COLORS.find((x) => x.name === b.dataset.name);
    b.title = it?.level ? `${nm} · ${tn(it.level)}` : nm;
  });
  document.querySelectorAll('.seg button[data-name], .chips button[data-name]').forEach((b) => (b.textContent = tn(b.dataset.name)));
  document.querySelectorAll('.fam-chips button').forEach((b) => (b.firstChild.textContent = t(`fam.${b.dataset.fam}`)));
  document.querySelectorAll('.sw-name').forEach((p) => {
    const it = ALL_COLORS.find((x) => x.name === p.dataset.name);
    p.textContent = it ? tn(it.name) + (it.level && !/^#/.test(it.level) ? ` · ${tn(it.level)}` : '') : '';
  });
  updateMaster();
  if (lastPalette) renderMusePalette(lastPalette);
  renderOutfit();
  if (state.tone) showTone(state.tone);
  placeKnob();
});

// Internet holati: yo'q bo'lsa — yuqorida tushunarli ogohlantirish (ko'zgu oflayn ham ishlaydi)
const netBar = Object.assign(document.createElement('div'), { className: 'net-bar', hidden: true });
netBar.setAttribute('role', 'status');
netBar.dataset.i18n = 'net.offline';
netBar.textContent = t('net.offline');
document.body.prepend(netBar);
const syncNet = (announce) => {
  netBar.hidden = navigator.onLine;
  document.body.classList.toggle('is-offline', !navigator.onLine);
  if (announce && navigator.onLine) toast(t('net.online'));
};
addEventListener('online', () => {
  syncNet(true);
  if (!$('#view-booking').hidden) booking.onShow();
});
addEventListener('offline', () => syncNet(false));
syncNet(false);

// PWA: service worker — oflayn rejim, push bildirishnomalar va AI modellarni keshlash
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) {
  addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').then(async () => {
      const reg = await navigator.serviceWorker.ready;
      // Trafikni tejash rejimida AI modellarni (~30 MB) oldindan yuklamaymiz — kamera yoqilganda yuklanadi
      if (!navigator.connection?.saveData) setTimeout(() => reg.active?.postMessage('warm-models'), 8000);
    }).catch((e) => console.warn('SW:', e));
  });
}
