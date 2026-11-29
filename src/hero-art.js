// Kirish kollaji: public/images/ da haqiqiy surat bo'lmasa, kartochkalarni loyihaning
// o'z render dvigateli bilan chizamiz (tirnoqlar — HandArt, lab — vektor shakl).
import { HandArt } from './handart.js';

function nailsArt(fig) {
  const W = 420, H = 520;
  const c = document.createElement('canvas');
  c.width = W; c.height = H;
  const ctx = c.getContext('2d');
  const bg = ctx.createLinearGradient(0, 0, W, H);
  bg.addColorStop(0, '#ffe3ec'); bg.addColorStop(1, '#ffc1d4');
  ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);

  // Barmoqlar: [x, uchi y], pastdan chiqib turadi
  const fingers = [[0.2, 0.30], [0.4, 0.2], [0.6, 0.23], [0.8, 0.34]];
  const fw = W * 0.17;
  for (const [fx, ty] of fingers) {
    const x = fx * W - fw / 2, y = ty * H;
    const g = ctx.createLinearGradient(x, 0, x + fw, 0);
    g.addColorStop(0, '#d99a7c'); g.addColorStop(0.35, '#f6c9ae'); g.addColorStop(0.7, '#efbb9d'); g.addColorStop(1, '#cf8e70');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.roundRect(x, y, fw, H - y + 40, [fw / 2, fw / 2, 0, 0]);
    ctx.fill();
    // bo'g'im chiziqlari
    ctx.strokeStyle = 'rgba(150, 80, 60, .25)';
    ctx.lineWidth = 1.5;
    for (const k of [0.36, 0.40]) {
      ctx.beginPath();
      ctx.moveTo(x + fw * 0.25, y + (H - y) * k);
      ctx.quadraticCurveTo(x + fw / 2, y + (H - y) * k + 4, x + fw * 0.75, y + (H - y) * k);
      ctx.stroke();
    }
  }
  // Nuqtalar (normallashgan): bosh barmoq ko'rinmaydi (hammasi bir nuqtada)
  const lm = Array.from({ length: 21 }, () => ({ x: -1, y: -1, z: 0 }));
  const idx = [[8, 7, 6, 5], [12, 11, 10, 9], [16, 15, 14, 13], [20, 19, 18, 17]];
  fingers.forEach(([fx, ty], i) => {
    const [tip, dip, pip, mcp] = idx[i];
    const len = 1 - ty;
    lm[tip] = { x: fx, y: ty + 0.012, z: 0 };
    lm[dip] = { x: fx, y: ty + len * 0.25, z: 0 };
    lm[pip] = { x: fx, y: ty + len * 0.55, z: 0 };
    lm[mcp] = { x: fx, y: ty + len * 0.9, z: 0 };
  });
  const art = new HandArt();
  art.resize(W, H);
  // Tirnoq uchi yuqoriga qarasin: dvigatel distal bo'g'imdan uchga qarab chizadi
  art.drawNails([{ landmarks: lm, handedness: 'Left' }], { on: true, always: true, color: '#e8256f', design: 'mono', shape: 'almond', finish: 'gloss' });
  ctx.drawImage(art.canvas, 0, 0);
  // bitta aksent tirnoq — tilla varaq
  const one = Array.from({ length: 21 }, () => ({ x: -1, y: -1, z: 0 }));
  [12, 11, 10, 9].forEach((k) => (one[k] = lm[k]));
  art.drawNails([{ landmarks: one, handedness: 'Left' }], { on: true, always: true, color: '#f7f3ee', design: 'foil', shape: 'almond', finish: 'gloss' });
  ctx.drawImage(art.canvas, 0, 0);
  c.style.cssText = 'width:100%;height:100%;object-fit:cover;display:block;position:relative;z-index:1';
  fig.prepend(c);
}

function lipsArt(fig) {
  const svg = `
  <svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid slice" style="width:100%;height:100%;display:block;position:relative;z-index:1">
    <defs>
      <radialGradient id="sk" cx="50%" cy="45%" r="70%"><stop offset="0" stop-color="#ffe2d3"/><stop offset="1" stop-color="#f0b79c"/></radialGradient>
      <linearGradient id="lp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff4f8b"/><stop offset=".55" stop-color="#d81b60"/><stop offset="1" stop-color="#9c0f45"/></linearGradient>
      <linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    </defs>
    <rect width="400" height="400" fill="url(#sk)"/>
    <path d="M70 205 C110 160 160 150 200 172 C240 150 290 160 330 205 C290 214 240 220 200 214 C160 220 110 214 70 205Z" fill="url(#lp)"/>
    <path d="M70 205 C120 220 160 224 200 222 C240 224 280 220 330 205 C300 262 250 286 200 286 C150 286 100 262 70 205Z" fill="url(#lp)"/>
    <path d="M78 206 C130 214 270 214 322 206" stroke="#6d0a32" stroke-width="3" fill="none" opacity=".6"/>
    <ellipse cx="200" cy="248" rx="58" ry="12" fill="url(#gl)"/>
    <ellipse cx="160" cy="182" rx="22" ry="5" fill="#fff" opacity=".45"/>
  </svg>`;
  fig.insertAdjacentHTML('afterbegin', svg);
}

function hairArt(fig) {
  // Balayage to'lqinlari: yuzlab yupqa tolalar, ildizda to'q, uchida asal-oltin
  const W = 420, H = 600;
  const c = document.createElement('canvas');
  c.width = W; c.height = H;
  const ctx = c.getContext('2d');
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#3a1a12'); bg.addColorStop(1, '#5c2a18');
  ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 520; i++) {
    const x0 = rnd() * W * 1.3 - W * 0.15;
    const amp = 18 + rnd() * 26, ph = rnd() * Math.PI * 2, f = 0.012 + rnd() * 0.006;
    const g = ctx.createLinearGradient(0, 0, 0, H);
    const light = rnd();
    g.addColorStop(0, `rgba(${60 + light * 30}, ${25 + light * 15}, 15, .9)`);
    g.addColorStop(0.45, `rgba(${150 + light * 60}, ${70 + light * 40}, ${30 + light * 20}, .85)`);
    g.addColorStop(1, `rgba(${235 + light * 20}, ${170 + light * 50}, ${100 + light * 60}, .9)`);
    ctx.strokeStyle = g;
    ctx.lineWidth = 0.6 + rnd() * 1.6;
    ctx.beginPath();
    for (let y = -10; y <= H + 10; y += 8) {
      const x = x0 + Math.sin(y * f + ph) * amp * (0.4 + y / H);
      y < 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  // yorug'lik blikasi
  const sh = ctx.createLinearGradient(0, H * 0.25, W, H * 0.45);
  sh.addColorStop(0, 'rgba(255,255,255,0)'); sh.addColorStop(0.5, 'rgba(255,230,190,.28)'); sh.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = sh; ctx.fillRect(0, 0, W, H);
  c.style.cssText = 'width:100%;height:100%;object-fit:cover;display:block;position:relative;z-index:1';
  fig.prepend(c);
}

export function renderHeroArt() {
  // public/images/ da surat bo'lmasa (404), <img> ni olib tashlab, o'rniga chizamiz
  document.querySelectorAll('.ph img').forEach((img) => {
    const drop = () => img.remove();
    if (img.complete && img.naturalWidth === 0) drop();
    else img.addEventListener('error', drop, { once: true });
  });
  const run = () => {
    document.querySelectorAll('.ph img').forEach((img) => { if (img.complete && img.naturalWidth === 0) img.remove(); });
    const nails = document.querySelector('.ph-nails');
    const lips = document.querySelector('.ph-makeup');
    const hair = document.querySelector('.ph-hair');
    if (hair && !hair.querySelector('img, canvas')) hairArt(hair);
    if (nails && !nails.querySelector('img, canvas')) nailsArt(nails);
    if (lips && !lips.querySelector('img, svg')) lipsArt(lips);
  };
  if (document.readyState === 'complete') run(); else addEventListener('load', run, { once: true });
}
