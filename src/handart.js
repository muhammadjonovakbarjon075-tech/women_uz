// QO'L SAN'ATI: shellac (gel-lak) tirnoq dizaynlari + xina (mehendi) naqshlari.
// Qo'lning 21 nuqtasidan har bir tirnoqning joyi, yo'nalishi va o'lchami hisoblanadi.
// Tirnoqlar alohida RGBA qatlamga, xina esa yuz niqobi kanvasining B kanaliga chiziladi
// (shaderda "multiply" bilan teriga singadi — xuddi haqiqiy xina kabi).
import { registerNames } from './i18n.js';

// [uch, distal bo'g'im, proksimal bo'g'im, asos] — bosh barmoq, ko'rsatkich, o'rta, nomsiz, jimjiloq
const FINGERS = [
  [4, 3, 2, 1],
  [8, 7, 6, 5],
  [12, 11, 10, 9],
  [16, 15, 14, 13],
  [20, 19, 18, 17],
];

export const NAIL_SHAPES = {
  almond: { label: 'Badam', ext: 0.32, tip: 'point', taper: 0.55 },
  oval: { label: 'Oval', ext: 0.18, tip: 'round', taper: 0.85 },
  square: { label: 'Kvadrat', ext: 0.16, tip: 'flat', taper: 1.0 },
  ballerina: { label: 'Ballerina', ext: 0.42, tip: 'flat', taper: 0.62 },
  stiletto: { label: 'Stiletto', ext: 0.6, tip: 'sharp', taper: 0.3 },
};

export const NAIL_DESIGNS = {
  mono: 'Mono',
  french: 'Fransuzcha',
  ombre: 'Ombre',
  chrome: 'Xrom',
  cateye: 'Mushuk ko\'zi',
  glitter: 'Uchqun',
  marble: 'Marmar',
  moon: 'Oy-lunula',
  foil: 'Tilla varaq',
  aura: 'Aura',
  glazed: 'Marvarid glazur',
  microfrench: 'Mikro-french',
  tortoise: 'Toshbaqa kosasi',
  dots: 'Nuqtalar',
  lines: 'Oltin chiziq',
  heart: 'Yurakcha',
  flower: 'Gulcha',
  stars: 'Yulduzcha',
};

// Shellac kolleksiyasi. fam — filtr oilasi, ru — ruscha nom.
const N = (name, ru, hex, fam) => ({ name, ru, hex, fam });
export const NAIL_FAMS = ['nude', 'red', 'pastel', 'bright', 'dark', 'metal'];
export const SHELLAC = [
  N('Sut-pushti', null, '#f3c9cf', 'nude'),
  N('Baleriná', null, '#eab4bd', 'nude'),
  N('Changli atirgul', null, '#c98a90', 'nude'),
  N('Klassik qizil', null, '#b0101c', 'red'),
  N('Bordo', null, '#5a0f1e', 'dark'),
  N('Marjon', null, '#ef6b57', 'bright'),
  N('Lilak', null, '#c4a6dc', 'pastel'),
  N('Shalfey', null, '#a9b79b', 'pastel'),
  N('Moviy tun', null, '#1d2a52', 'dark'),
  N('Qora lak', null, '#141114', 'dark'),
  N('Sut oq', null, '#f7f3ee', 'nude'),
  N('Tilla', null, '#c9a14e', 'metal'),
  N('Bej', 'Бежевый', '#e2c2aa', 'nude'),
  N('Qumli', null, '#d8b4a0', 'nude'),
  N('Sutli kofe', null, '#c4a08a', 'nude'),
  N('Kapuchino', null, '#b8927c', 'nude'),
  N('Taupe', null, '#9a8478', 'nude'),
  N('Barbi', null, '#ec5c94', 'red'),
  N('Fuksiya', null, '#d0267a', 'red'),
  N('Malina', null, '#b8204e', 'red'),
  N('Olov', 'Огонь', '#e02a1e', 'red'),
  N('Rubin', null, '#8e0a24', 'red'),
  N('Marsala', null, '#7a2e36', 'red'),
  N('Yalpiz', null, '#b8e0cc', 'pastel'),
  N('Osmon ko\'k', 'Небесно-голубой', '#b8d4ec', 'pastel'),
  N('Vanil', null, '#f4e4b8', 'pastel'),
  N('Shaftoli', null, '#f7c2a6', 'pastel'),
  N('Lavanda', null, '#cdb8e4', 'pastel'),
  N('Pista', 'Фисташка', '#c8dca0', 'pastel'),
  N('Limon', 'Лимон', '#f2dc4a', 'bright'),
  N('Apelsin', null, '#f07028', 'bright'),
  N('Neon pushti', 'Неоново-розовый', '#ff4f9a', 'bright'),
  N('Firuza', null, '#1aa0a0', 'bright'),
  N('Elektrik ko\'k', 'Электрик', '#1e4ed8', 'bright'),
  N('Zumrad', null, '#0e6a50', 'bright'),
  N('Binafsha', null, '#6a2a9a', 'bright'),
  N('Shokolad', null, '#4a2a22', 'dark'),
  N('Baqlajon', null, '#3a1a30', 'dark'),
  N('Qora gilos', null, '#3e0c1a', 'dark'),
  N('Archa yashil', 'Хвойный', '#1e3a2a', 'dark'),
  N('Grafit', null, '#3a3a3e', 'dark'),
  N('Kumush', null, '#c8ccd2', 'metal'),
  N('Atirgul oltin', null, '#d8a090', 'metal'),
  N('Bronza', 'Бронза', '#a06a3a', 'metal'),
  N('Shampan', null, '#e8d8b8', 'metal'),
];

export const HENNA_STYLES = {
  classic: 'Klassik',
  arabic: 'Arabcha',
  bridal: 'Kelin',
  fingers: 'Barmoqlar',
  cuff: 'Bilaguzuk',
  geo: 'Geometrik',
  minimal: 'Minimal',
  vine: 'Gulpech',
  royal: 'Shohona',
  lotus: 'Lotus',
  paisley: 'Bodom yo\'li',
  mandala: 'Mandala',
  leafy: 'Barglar',
};
export const HENNA_COLORS = [
  { name: 'Yangi xina', hex: '#b5541f', mode: 0 },
  { name: 'Yetilgan xina', hex: '#6b2412', mode: 0 },
  { name: 'Qora xina', hex: '#2a1610', mode: 0 },
  { name: 'Oq xina', hex: '#ffffff', mode: 1 },
  { name: 'Apelsin xina', ru: 'Оранжевая хна', hex: '#c8641e', mode: 0 },
  { name: 'Qizil xina', ru: 'Красная хна', hex: '#9a2a14', mode: 0 },
  { name: 'Olcha xina', ru: 'Вишнёвая хна', hex: '#7a1e18', mode: 0 },
  { name: 'Shokolad xina', ru: 'Шоколадная хна', hex: '#4a2016', mode: 0 },
  { name: 'Jagua', ru: 'Джагуа (сине-чёрная)', hex: '#1e2228', mode: 0 },
];

function rng(seed) {
  return () => {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const shade = (hex, k) => {
  const n = parseInt(hex.slice(1), 16);
  const f = (v) => Math.round(Math.min(255, Math.max(0, k >= 0 ? v + (255 - v) * k : v * (1 + k))));
  return `rgb(${f((n >> 16) & 255)},${f((n >> 8) & 255)},${f(n & 255)})`;
};

const luma = (hex) => {
  const n = parseInt(hex.slice(1), 16);
  return (0.2126 * ((n >> 16) & 255) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255)) / 255;
};

export class HandArt {
  constructor() {
    this.canvas = document.createElement('canvas');
    this.ctx = this.canvas.getContext('2d');
    this.prev = []; // oldingi kadrdagi (silliqlangan) qo'l nuqtalari
  }

  resize(w, h) {
    if (this.canvas.width !== w || this.canvas.height !== h) { this.canvas.width = w; this.canvas.height = h; }
  }

  /** Nuqtalarni vaqt bo'yicha silliqlash — tirnoqlar "titramasin" */
  stabilize(hands, alpha) {
    // 1) Takroriy aniqlashlarni olib tashlaymiz: past ishonch chegarasida MediaPipe bitta qo'lni
    //    ikki marta topishi mumkin (markazlari deyarli ustma-ust).
    const center = (lm) => ({ x: (lm[0].x + lm[9].x) / 2, y: (lm[0].y + lm[9].y) / 2 });
    const size = (lm) => Math.hypot(lm[0].x - lm[9].x, lm[0].y - lm[9].y);
    const uniq = [];
    for (const h of hands) {
      const c = center(h.landmarks), s0 = size(h.landmarks);
      if (!uniq.some((u) => { const cu = center(u.landmarks); return Math.hypot(c.x - cu.x, c.y - cu.y) < Math.max(s0, size(u.landmarks)) * 0.5; })) uniq.push(h);
    }
    // 2) Oldingi kadr bilan qo'llarni yorliq bo'yicha emas, eng yaqin joylashuv bo'yicha bog'laymiz
    //    (ikki nusxa bir xil "Left" yorlig'ini olsa, nuqtalari aralashib ketmasin).
    const prevList = this.prev ?? [];
    const used = new Set();
    const out = uniq.map((h) => {
      const c = center(h.landmarks);
      let best = -1, bd = Infinity;
      prevList.forEach((p, i) => {
        if (used.has(i)) return;
        const cp = center(p);
        const d = Math.hypot(c.x - cp.x, c.y - cp.y);
        if (d < bd) { bd = d; best = i; }
      });
      const prev = best >= 0 && bd < size(h.landmarks) ? prevList[best] : null;
      if (prev) used.add(best);
      const lm = h.landmarks.map((p, i) => {
        if (!prev) return { x: p.x, y: p.y, z: p.z };
        const q = prev[i];
        // Katta harakatda tezroq ergashamiz, kichik titrashni so'ndiramiz
        const d = Math.hypot(p.x - q.x, p.y - q.y);
        const a = d > 0.03 ? 1 : alpha;
        return { x: q.x + (p.x - q.x) * a, y: q.y + (p.y - q.y) * a, z: p.z };
      });
      return { ...h, landmarks: lm };
    });
    this.prev = out.map((h) => h.landmarks);
    return out;
  }

  /** Kaftning orqa tomoni kameraga qaraganmi? (tirnoqlar faqat shunda ko'rinadi) */
  static backFacing(h) {
    const lm = h.landmarks;
    const v1 = { x: lm[5].x - lm[0].x, y: lm[5].y - lm[0].y };
    const v2 = { x: lm[17].x - lm[0].x, y: lm[17].y - lm[0].y };
    const cross = v1.x * v2.y - v1.y * v2.x;
    // Kadr oynalanmagan holda beriladi (kamera ham, surat ham). Real suratlarda tekshirilgan:
    // MediaPipe yorlig'i haqiqiy qo'lga mos keladi (tests/fixtures/hands.json).
    const right = h.handedness === 'Right';
    return right ? cross > 0 : cross < 0;
  }

  /** Barmoq bukilganmi: uchi bilakka o'rta bo'g'imdan yaqinroq */
  static fingerCurled(lm, tip, pip) {
    const d = (a, b) => Math.hypot(lm[a].x - lm[b].x, lm[a].y - lm[b].y);
    return d(tip, 0) < d(pip, 0) * 1.02;
  }

  // ---------------------------------------------------------------- TIRNOQLAR
  drawNails(hands, o) {
    const { ctx, canvas } = this;
    const W = canvas.width, H = canvas.height;
    ctx.clearRect(0, 0, W, H);
    if (!o.on) return 0;
    let drawn = 0;
    for (const h of hands) {
      // Faqat ishonchli holatda chizamiz: kaftning orqa tomoni ko'ringan.
      // Real suratlardagi sinov: musht holatida (barmoqlar bukilgan) MediaPipe nuqtalari ishonchsiz —
      // lakni noto'g'ri joyga chizgandan ko'ra, foydalanuvchiga to'g'ri holatni maslahat bergan ma'qul.
      if (!o.always && !HandArt.backFacing(h)) continue;
      const P = (i) => ({ x: h.landmarks[i].x * W, y: h.landmarks[i].y * H });
      FINGERS.forEach(([tip, dip, pip], f) => {
        const curled = f > 0 && HandArt.fingerCurled(h.landmarks, tip, pip);
        const T = P(tip), D = P(dip), Pp = P(pip);
        const dx = T.x - D.x, dy = T.y - D.y;
        const seg = Math.hypot(dx, dy);
        // Barmoq bukilganda distal bo'g'im qisqa ko'rinadi — proksimal bilan cheklaymiz
        const ref = Math.max(seg, Math.hypot(D.x - Pp.x, D.y - Pp.y) * 0.75);
        if (ref < 6) return;
        const ang = Math.atan2(dy, dx);
        const len = ref * 0.66;
        const wid = ref * (f === 0 ? 0.62 : 0.52);
        // Yoyilgan barmoq: tirnoq distal falanganing o'rtasidan uchga yaqin.
        // Bukilgan barmoq kameraga uchidan qaraydi: tirnoqning erkin cheti barmoq uchida turadi.
        const ux = dx / (seg || 1), uy = dy / (seg || 1);
        const cx = curled ? T.x - ux * len * 0.42 : D.x + dx * 0.58;
        const cy = curled ? T.y - uy * len * 0.42 : D.y + dy * 0.58;
        ctx.save();
        ctx.translate(cx, cy);
        ctx.rotate(ang);
        this.#nail(ctx, len, wid, o, f + (h.handedness === 'Left' ? 0 : 10));
        drawn++;
        ctx.restore();
      });
    }
    return drawn;
  }

  #nailPath(ctx, L, Wd, shape) {
    const s = NAIL_SHAPES[shape] ?? NAIL_SHAPES.almond;
    const x0 = -L * 0.5;              // kutikula
    const x1 = L * 0.5;               // erkin chet boshlanishi
    const xt = x1 + L * s.ext;        // uchi
    const hw = Wd / 2, tw = hw * s.taper;
    ctx.beginPath();
    ctx.moveTo(x0 + hw * 0.5, -hw);
    ctx.lineTo(x1, -hw);
    if (s.tip === 'flat') {
      ctx.quadraticCurveTo(xt - L * 0.08, -tw * 1.05, xt, -tw);
      ctx.lineTo(xt, tw);
      ctx.quadraticCurveTo(xt - L * 0.08, tw * 1.05, x1, hw);
    } else if (s.tip === 'round') {
      ctx.bezierCurveTo(xt, -hw, xt + L * 0.06, -tw * 0.4, xt, 0);
      ctx.bezierCurveTo(xt + L * 0.06, tw * 0.4, xt, hw, x1, hw);
    } else {
      const k = s.tip === 'sharp' ? 0.15 : 0.45;
      ctx.bezierCurveTo(x1 + (xt - x1) * 0.6, -hw, xt, -tw * k, xt, 0);
      ctx.bezierCurveTo(xt, tw * k, x1 + (xt - x1) * 0.6, hw, x1, hw);
    }
    ctx.lineTo(x0 + hw * 0.5, hw);
    // kutikula — yumaloq yoy
    ctx.quadraticCurveTo(x0 - hw * 0.35, 0, x0 + hw * 0.5, -hw);
    ctx.closePath();
    return { x0, xt, hw };
  }

  #nail(ctx, L, Wd, o, seed) {
    const { x0, xt, hw } = this.#nailPath(ctx, L, Wd, o.shape);
    const c = o.color;
    const r = rng(seed * 9973 + 17);
    ctx.save();
    ctx.clip();
    const full = (style) => { ctx.fillStyle = style; ctx.fillRect(x0 - hw, -hw * 1.5, xt - x0 + hw * 2, hw * 3); };
    const lin = (a, b, stops) => {
      const g = ctx.createLinearGradient(a[0], a[1], b[0], b[1]);
      stops.forEach(([t, col]) => g.addColorStop(t, col));
      return g;
    };
    // Tirnoqning qavariqligi: ko'ndalang soya
    const body = lin([0, -hw], [0, hw], [[0, shade(c, -0.18)], [0.45, c], [1, shade(c, -0.28)]]);

    switch (o.design) {
      case 'french': {
        full(lin([0, -hw], [0, hw], [[0, '#e9b9b9'], [0.5, '#f5d3d1'], [1, '#e2abab']]));
        ctx.fillStyle = c;
        ctx.beginPath();
        const sx = xt - (xt - x0) * 0.3;
        ctx.moveTo(xt + 5, -hw * 2);
        ctx.lineTo(sx + hw * 0.35, -hw * 2);
        ctx.quadraticCurveTo(sx - hw * 0.6, 0, sx + hw * 0.35, hw * 2);
        ctx.lineTo(xt + 5, hw * 2);
        ctx.fill();
        break;
      }
      case 'ombre':
        full(lin([x0, 0], [xt, 0], [[0, '#f4d4d2'], [0.35, '#f4d4d2'], [1, c]]));
        full(lin([0, -hw], [0, hw], [[0, 'rgba(0,0,0,.12)'], [0.5, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,.18)']]));
        break;
      case 'chrome':
        full(lin([x0, -hw], [xt, hw], [[0, shade(c, -0.45)], [0.25, shade(c, 0.55)], [0.45, shade(c, -0.25)], [0.65, shade(c, 0.75)], [0.85, shade(c, -0.3)], [1, shade(c, 0.4)]]));
        break;
      case 'cateye': {
        full(shade(c, -0.7));
        const g = lin([x0, -hw], [xt, hw], [[0.25, 'rgba(255,255,255,0)'], [0.5, shade(c, 0.6)], [0.75, 'rgba(255,255,255,0)']]);
        ctx.globalCompositeOperation = 'lighter';
        full(g);
        ctx.globalCompositeOperation = 'source-over';
        break;
      }
      case 'glitter':
        full(body);
        for (let i = 0; i < 26; i++) {
          const x = x0 + r() * (xt - x0), y = (r() - 0.5) * hw * 2;
          ctx.fillStyle = r() > 0.5 ? 'rgba(255,248,225,.95)' : shade('#c9a14e', r() * 0.5);
          ctx.beginPath();
          ctx.arc(x, y, Math.max(0.6, hw * (0.04 + r() * 0.07)), 0, Math.PI * 2);
          ctx.fill();
        }
        break;
      case 'marble': {
        full(lin([0, -hw], [0, hw], [[0, '#ece7e4'], [0.5, '#faf8f6'], [1, '#e4dedb']]));
        ctx.strokeStyle = c;
        ctx.lineCap = 'round';
        for (let i = 0; i < 3; i++) {
          ctx.globalAlpha = 0.35 + r() * 0.5;
          ctx.lineWidth = hw * (0.05 + r() * 0.12);
          ctx.beginPath();
          ctx.moveTo(x0 + r() * L * 0.3, (r() - 0.5) * hw * 2);
          ctx.bezierCurveTo(x0 + L * 0.3, (r() - 0.5) * hw * 3, x0 + L * 0.7, (r() - 0.5) * hw * 3, xt, (r() - 0.5) * hw * 2);
          ctx.stroke();
        }
        ctx.globalAlpha = 1;
        break;
      }
      case 'moon':
        full(body);
        ctx.fillStyle = lin([x0, -hw], [x0 + hw, hw], [[0, '#a37b32'], [0.5, '#f0d48a'], [1, '#b38a3e']]);
        ctx.beginPath();
        ctx.ellipse(x0 - hw * 0.1, 0, hw * 0.75, hw * 0.95, 0, -Math.PI / 2, Math.PI / 2);
        ctx.fill();
        break;
      case 'foil':
        full(body);
        for (let i = 0; i < 5; i++) {
          const x = x0 + r() * (xt - x0), y = (r() - 0.5) * hw * 1.6, s = hw * (0.2 + r() * 0.35);
          ctx.fillStyle = lin([x - s, y - s], [x + s, y + s], [[0, '#a57d35'], [0.5, '#f6dc95'], [1, '#b08840']]);
          ctx.beginPath();
          ctx.moveTo(x, y - s);
          ctx.lineTo(x + s * (0.6 + r() * 0.5), y - s * 0.2);
          ctx.lineTo(x + s * 0.3, y + s * (0.6 + r() * 0.4));
          ctx.lineTo(x - s * (0.5 + r() * 0.5), y + s * 0.3);
          ctx.closePath();
          ctx.fill();
        }
        break;
      case 'aura': {
        // aura: markazdan yoyilgan yumshoq nur, chetlari sutli
        full(lin([0, -hw], [0, hw], [[0, '#efd9d6'], [0.5, '#f8ebe8'], [1, '#e6cdca']]));
        const cx = (x0 + xt) / 2, g = ctx.createRadialGradient(cx, 0, 0, cx, 0, (xt - x0) * 0.62);
        g.addColorStop(0, c); g.addColorStop(0.45, shade(c, 0.15)); g.addColorStop(1, 'rgba(255,255,255,0)');
        full(g);
        break;
      }
      case 'glazed': {
        // "glazed donut": sutli asos + marvarid tovlanishi
        full(lin([0, -hw], [0, hw], [[0, shade(c, 0.35)], [0.5, shade(c, 0.6)], [1, shade(c, 0.25)]]));
        ctx.globalCompositeOperation = 'screen';
        full(lin([x0, -hw], [xt, hw], [[0, 'rgba(255,255,255,0)'], [0.35, 'rgba(255,235,245,.55)'], [0.5, 'rgba(225,240,255,.6)'], [0.65, 'rgba(255,250,230,.5)'], [1, 'rgba(255,255,255,0)']]));
        ctx.globalCompositeOperation = 'source-over';
        break;
      }
      case 'microfrench': {
        full(lin([0, -hw], [0, hw], [[0, '#ecc4c2'], [0.5, '#f7dcda'], [1, '#e4b6b4']]));
        ctx.strokeStyle = c;
        ctx.lineWidth = Math.max(1, hw * 0.16);
        ctx.beginPath();
        ctx.moveTo(xt - L * 0.1, -hw * 1.2);
        ctx.quadraticCurveTo(xt - L * 0.02 - hw * 0.25, 0, xt - L * 0.1, hw * 1.2);
        ctx.stroke();
        break;
      }
      case 'tortoise': {
        // toshbaqa kosasi: asal-amber asos ustida to'q, xira dog'lar
        full(lin([0, -hw], [0, hw], [[0, '#7a4416'], [0.5, '#b8742a'], [1, '#6e3a12']]));
        ctx.filter = `blur(${Math.max(0.6, hw * 0.14)}px)`;
        for (let i = 0; i < 9; i++) {
          ctx.fillStyle = r() > 0.4 ? 'rgba(40,16,6,.75)' : 'rgba(90,40,10,.6)';
          ctx.beginPath();
          ctx.ellipse(x0 + r() * (xt - x0), (r() - 0.5) * hw * 2, hw * (0.15 + r() * 0.3), hw * (0.1 + r() * 0.22), r() * 3, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.filter = 'none';
        break;
      }
      case 'dots':
        full(body);
        ctx.fillStyle = luma(c) > 0.6 ? '#2a1a1e' : '#fff7f2';
        for (let i = 0; i < 3; i++) {
          ctx.beginPath();
          ctx.arc(x0 + (xt - x0) * (0.3 + i * 0.2), (i % 2 ? 0.3 : -0.3) * hw, hw * 0.13, 0, Math.PI * 2);
          ctx.fill();
        }
        break;
      case 'lines':
        full(body);
        ctx.strokeStyle = lin([x0, 0], [xt, 0], [[0, '#a57d35'], [0.5, '#f6dc95'], [1, '#b08840']]);
        ctx.lineWidth = Math.max(0.8, hw * 0.1);
        ctx.beginPath(); ctx.moveTo(x0 + L * 0.15, -hw * 1.5); ctx.lineTo(xt, hw * 0.6); ctx.stroke();
        ctx.lineWidth = Math.max(0.6, hw * 0.05);
        ctx.beginPath(); ctx.moveTo(x0 + L * 0.35, -hw * 1.5); ctx.lineTo(xt + L * 0.1, hw * 0.2); ctx.stroke();
        break;
      case 'heart': {
        full(lin([0, -hw], [0, hw], [[0, '#efd6d4'], [0.5, '#fbeeec'], [1, '#e8cac7']]));
        // yurakcha uchi tirnoq uchiga qaragan
        const hx = (x0 + xt) / 2 + L * 0.05, s2 = hw * 0.55;
        ctx.save(); ctx.translate(hx, 0); ctx.rotate(Math.PI / 2);
        ctx.fillStyle = c;
        ctx.beginPath();
        ctx.moveTo(0, s2 * 0.35);
        ctx.bezierCurveTo(-s2 * 1.1, -s2 * 0.4, -s2 * 0.4, -s2 * 1.05, 0, -s2 * 0.45);
        ctx.bezierCurveTo(s2 * 0.4, -s2 * 1.05, s2 * 1.1, -s2 * 0.4, 0, s2 * 0.35);
        ctx.fill();
        ctx.restore();
        break;
      }
      case 'flower': {
        full(body);
        const fx = x0 + (xt - x0) * 0.62, fy = (r() - 0.5) * hw * 0.5, pr = hw * 0.32;
        ctx.fillStyle = luma(c) > 0.6 ? '#c8457a' : '#fffaf6';
        for (let k = 0; k < 5; k++) {
          const a = (k / 5) * Math.PI * 2;
          ctx.beginPath(); ctx.arc(fx + Math.cos(a) * pr * 0.55, fy + Math.sin(a) * pr * 0.55, pr * 0.42, 0, Math.PI * 2); ctx.fill();
        }
        ctx.fillStyle = '#e8b84a';
        ctx.beginPath(); ctx.arc(fx, fy, pr * 0.3, 0, Math.PI * 2); ctx.fill();
        break;
      }
      case 'stars':
        full(body);
        for (let i = 0; i < 4; i++) {
          const sx = x0 + (0.2 + r() * 0.7) * (xt - x0), sy = (r() - 0.5) * hw * 1.3, sr = hw * (0.08 + r() * 0.12);
          ctx.fillStyle = r() > 0.5 ? '#fff4d6' : '#e9c46a';
          ctx.beginPath();
          for (let k = 0; k < 8; k++) {
            const a = (k / 8) * Math.PI * 2, rr = k % 2 ? sr * 0.35 : sr;
            ctx.lineTo(sx + Math.cos(a) * rr, sy + Math.sin(a) * rr);
          }
          ctx.closePath(); ctx.fill();
        }
        break;
      default:
        full(body);
    }

    // Lak qoplamasi: glyanets — yorug' blik, mat — yumshoq tuman
    if (o.finish === 'gloss') {
      ctx.fillStyle = 'rgba(255,255,255,.55)';
      ctx.beginPath();
      ctx.ellipse(x0 + L * 0.45, -hw * 0.42, L * 0.38, hw * 0.13, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.25)';
      ctx.beginPath();
      ctx.ellipse(x0 + L * 0.2, hw * 0.35, L * 0.12, hw * 0.06, 0, 0, Math.PI * 2);
      ctx.fill();
    } else {
      full('rgba(255,255,255,.08)');
    }
    ctx.restore();

    // kutikula chegarasi
    this.#nailPath(ctx, L, Wd, o.shape);
    ctx.strokeStyle = 'rgba(80,30,30,.28)';
    ctx.lineWidth = Math.max(0.6, hw * 0.05);
    ctx.stroke();
  }

  // ---------------------------------------------------------------- XINA
  /** Xinani niqob kanvasining ko'k kanaliga chizadi (shader rangini o'zi beradi). */
  drawHenna(ctx, hands, o) {
    if (!o.on || !hands.length) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = '#00f';
    ctx.fillStyle = '#00f';
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.filter = 'blur(0.55px)';
    for (const h of hands) {
      const P = (i) => ({ x: h.landmarks[i].x * W, y: h.landmarks[i].y * H });
      const w0 = P(0), m9 = P(9);
      const handLen = Math.hypot(m9.x - w0.x, m9.y - w0.y);
      if (handLen < 20) continue;
      // haqiqiy xina konusi chizig'i ~1–1.5 mm: qo'l uzunligiga nisbatan juda ingichka
      const lw = Math.max(1.1, handLen * 0.012);
      ctx.lineWidth = lw;
      const base = [0, 5, 9, 13, 17].map(P);
      const c = { x: base.reduce((a, p) => a + p.x, 0) / 5, y: base.reduce((a, p) => a + p.y, 0) / 5 };
      const ang = Math.atan2(m9.y - w0.y, m9.x - w0.x);
      const R = handLen * 0.3;
      const ax = { x: (m9.x - w0.x) / handLen, y: (m9.y - w0.y) / handLen };          // qo'l o'qi
      const handW = Math.hypot(P(5).x - P(17).x, P(5).y - P(17).y);
      const wrist = { x: w0.x - ax.x * handLen * 0.06, y: w0.y - ax.y * handLen * 0.06 };
      const ctx2 = { P, c, ang, R, lw, handLen, handW, ax, wrist };

      switch (o.style) {
        case 'classic':
          this.#mandala(ctx, c.x, c.y, R, ang, lw);
          FINGERS.forEach(([tip, dip, pip, mcp]) => {
            this.#fingerBands(ctx, P(mcp), P(pip), P(dip), lw);
            this.#tipCap(ctx, P(tip), P(dip));
          });
          break;
        case 'arabic': this.#arabic(ctx, ctx2); break;
        case 'bridal': this.#bridal(ctx, ctx2); break;
        case 'fingers': this.#fingersOnly(ctx, ctx2); break;
        case 'cuff': this.#cuffChain(ctx, ctx2); break;
        case 'geo': this.#geo(ctx, ctx2); break;
        case 'minimal':
          this.#sun(ctx, c.x, c.y, R * 0.45, lw);
          [[8, 5], [12, 9]].forEach(([tip, mcp]) => this.#dotLine(ctx, P(mcp), P(tip), lw));
          this.#dotLine(ctx, P(0), c, lw);
          break;
        case 'royal':
          this.#bridal(ctx, ctx2);
          this.#flower(ctx, (P(5).x + P(17).x) / 2, (P(5).y + P(17).y) / 2, ctx2.handLen * 0.09, ang, ctx2.lw, 8);
          [2, 5].forEach((a) => this.#paisley(ctx, P(a).x, P(a).y, ctx2.handLen * 0.08, ang - 0.5, ctx2.lw));
          break;
        case 'lotus':
          this.#flower(ctx, c.x, c.y, R * 1.05, ang, ctx2.lw, 8);
          this.#flower(ctx, c.x, c.y, R * 0.55, ang + 0.2, ctx2.lw, 8);
          FINGERS.forEach(([tip, dip, , mcp]) => { this.#dotLine(ctx, this.#lerp(c, P(mcp), 0.62), P(mcp), ctx2.lw * 0.8); this.#tipCap(ctx, P(tip), P(dip)); });
          break;
        case 'paisley': {
          // bilakdan ko'rsatkich barmoqqa diagonal: kattadan kichikka bodomlar, oralarida nuqtali yo'l
          const from = this.#lerp(ctx2.wrist, P(17), 0.15), to = P(5);
          this.#dotLine(ctx, from, to, ctx2.lw * 0.8);
          const an = Math.atan2(to.y - from.y, to.x - from.x);
          for (let k = 0; k < 3; k++) {
            const q = this.#lerp(from, to, 0.18 + k * 0.3);
            this.#paisley(ctx, q.x, q.y, ctx2.handLen * (0.36 - k * 0.07), an + (k % 2 ? 0.9 : -0.9), ctx2.lw);
          }
          this.#vine(ctx, [P(5), P(6), P(7)], ctx2.lw, ctx2.handLen * 0.7);
          this.#tipCap(ctx, P(8), P(7));
          this.#tipCap(ctx, P(12), P(11));
          break;
        }
        case 'mandala':
          this.#mandala(ctx, c.x, c.y, R * 1.2, ang, ctx2.lw);
          FINGERS.forEach(([tip, dip]) => this.#tipCap(ctx, P(tip), P(dip)));
          break;
        case 'leafy':
          [[5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]].forEach(([m, p, d, tp]) => this.#vine(ctx, [P(m), P(p), P(d), P(tp)], ctx2.lw, ctx2.handLen * 0.6));
          this.#vine(ctx, [ctx2.wrist, c, P(9)], ctx2.lw, ctx2.handLen);
          break;
        default: {
          const pts = [P(0), c, P(5), P(6), P(7)];
          this.#vine(ctx, pts, lw, handLen);
          this.#tipCap(ctx, P(8), P(7));
        }
      }
    }
    ctx.restore();
  }

  // ---- yordamchi elementlar
  #lerp(a, b, t) { return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t }; }

  #leaf(ctx, x, y, len, ang, filled = true) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(ang);
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.bezierCurveTo(len * 0.3, -len * 0.32, len * 0.75, -len * 0.22, len, 0);
    ctx.bezierCurveTo(len * 0.75, len * 0.22, len * 0.3, len * 0.32, 0, 0);
    if (filled) ctx.fill();
    else {
      ctx.stroke();
      ctx.beginPath(); ctx.moveTo(len * 0.1, 0); ctx.lineTo(len * 0.8, 0); ctx.stroke();
    }
    ctx.restore();
  }

  // qatlamli gul (arab uslubi): tashqi barglar konturi + ichki to'ldirilgan barglar
  #flower(ctx, x, y, r, ang, lw, petals = 6) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(ang);
    for (let i = 0; i < petals; i++) {
      ctx.save();
      ctx.rotate((i / petals) * Math.PI * 2);
      ctx.beginPath();
      ctx.moveTo(r * 0.22, 0);
      ctx.bezierCurveTo(r * 0.45, -r * 0.5, r * 1.0, -r * 0.42, r, 0);
      ctx.bezierCurveTo(r * 1.0, r * 0.42, r * 0.45, r * 0.5, r * 0.22, 0);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(r * 0.3, 0);
      ctx.bezierCurveTo(r * 0.42, -r * 0.18, r * 0.62, -r * 0.16, r * 0.7, 0);
      ctx.bezierCurveTo(r * 0.62, r * 0.16, r * 0.42, r * 0.18, r * 0.3, 0);
      ctx.fill();
      ctx.restore();
    }
    ctx.beginPath(); ctx.arc(0, 0, r * 0.2, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, 0, r * 0.09, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  // paisley ("bodom") — ichida jingalak va nuqtalar
  #paisley(ctx, x, y, s, ang, lw) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(ang);
    ctx.beginPath();
    ctx.moveTo(0, s * 0.5);
    ctx.bezierCurveTo(-s * 0.6, s * 0.45, -s * 0.55, -s * 0.35, 0, -s * 0.38);
    ctx.bezierCurveTo(s * 0.45, -s * 0.4, s * 0.6, -s * 0.05, s * 0.2, s * 0.05);
    ctx.bezierCurveTo(s * 0.55, s * 0.3, s * 0.55, s * 0.62, s * 0.9, s * 0.9);
    ctx.bezierCurveTo(s * 0.4, s * 0.85, s * 0.25, s * 0.55, 0, s * 0.5);
    ctx.stroke();
    ctx.beginPath(); ctx.arc(-s * 0.08, 0, s * 0.16, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(-s * 0.08, 0, lw * 0.9, 0, Math.PI * 2); ctx.fill();
    for (let k = 0; k < 5; k++) {
      const a = Math.PI * 0.6 + k * 0.45;
      ctx.beginPath(); ctx.arc(Math.cos(a) * s * 0.62, Math.sin(a) * s * 0.55 - s * 0.05, lw * 0.75, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();
  }

  // bilakdagi bilaguzuk: ikki chiziq, orasida nuqtalar, pastida to'lqin
  #cuff(ctx, g, scale = 1) {
    const { wrist, ax, handW, lw } = g;
    const px = { x: -ax.y, y: ax.x };
    const half = handW * 0.62 * scale;
    const line = (off) => {
      ctx.beginPath();
      ctx.moveTo(wrist.x - px.x * half + ax.x * off, wrist.y - px.y * half + ax.y * off);
      ctx.quadraticCurveTo(wrist.x + ax.x * (off + handW * 0.06), wrist.y + ax.y * (off + handW * 0.06),
        wrist.x + px.x * half + ax.x * off, wrist.y + px.y * half + ax.y * off);
      ctx.stroke();
    };
    const gap = handW * 0.09;
    line(0); line(-gap);
    for (let i = 1; i < 12; i++) {
      const t = i / 12 * 2 - 1;
      const bow = (1 - t * t) * handW * 0.06;
      const x = wrist.x + px.x * half * t + ax.x * (-gap / 2 + bow), y = wrist.y + px.y * half * t + ax.y * (-gap / 2 + bow);
      ctx.beginPath(); ctx.arc(x, y, lw * 0.95, 0, Math.PI * 2); ctx.fill();
    }
    for (let i = 0; i < 10; i++) {
      const t = (i + 0.5) / 10 * 2 - 1;
      const bow = (1 - t * t) * handW * 0.06;
      const x = wrist.x + px.x * half * t + ax.x * bow, y = wrist.y + px.y * half * t + ax.y * bow;
      const a = Math.atan2(ax.y, ax.x);
      ctx.beginPath();
      ctx.arc(x + ax.x * gap * 0.35, y + ax.y * gap * 0.35, half / 10 * 0.95, a - Math.PI / 2, a + Math.PI / 2);
      ctx.stroke();
    }
  }

  #arabic(ctx, g) {
    const { P, lw, handLen } = g;
    // bilakning jimjiloq tomonidan ko'rsatkich barmoq uchiga diagonal gul yo'lagi
    const start = this.#lerp(P(0), P(17), 0.25);
    const mid = this.#lerp(P(0), P(5), 0.55);
    const pts = [start, this.#lerp(start, mid, 0.5), mid, P(5), P(6), P(7)];
    ctx.beginPath();
    ctx.moveTo(pts[0].x, pts[0].y);
    for (let i = 1; i < pts.length - 1; i++) {
      const m = this.#lerp(pts[i], pts[i + 1], 0.5);
      ctx.quadraticCurveTo(pts[i].x, pts[i].y, m.x, m.y);
    }
    ctx.stroke();
    this.#flower(ctx, mid.x, mid.y, handLen * 0.15, g.ang, lw, 7);
    const fl2 = this.#lerp(start, mid, 0.35);
    this.#flower(ctx, fl2.x, fl2.y, handLen * 0.085, g.ang + 0.5, lw, 6);
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      const an = Math.atan2(b.y - a.y, b.x - a.x);
      for (const t of [0.35, 0.75]) {
        const q = this.#lerp(a, b, t);
        const l = handLen * (i < 3 ? 0.1 : 0.065);
        this.#leaf(ctx, q.x, q.y, l, an - 0.85, i % 2 === 0);
        this.#leaf(ctx, q.x, q.y, l * 0.85, an + 0.85, i % 2 === 1);
      }
    }
    this.#paisley(ctx, P(2).x, P(2).y, handLen * 0.12, g.ang - 0.6, lw);
    this.#tipCap(ctx, P(8), P(7));
    this.#tipCap(ctx, P(4), P(3));
    // o'rta va nomsiz barmoqda yengil novda
    [[12, 11, 10], [16, 15, 14]].forEach(([tip, dip, pip]) => {
      const a = P(pip), b = P(dip);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      const an = Math.atan2(b.y - a.y, b.x - a.x);
      this.#leaf(ctx, (a.x + b.x) / 2, (a.y + b.y) / 2, handLen * 0.05, an - 0.8);
      this.#leaf(ctx, (a.x + b.x) / 2, (a.y + b.y) / 2, handLen * 0.05, an + 0.8);
      this.#tipCap(ctx, P(tip), P(dip));
    });
  }

  #bridal(ctx, g) {
    const { P, c, R, ang, lw } = g;
    this.#mandala(ctx, c.x, c.y, R * 1.12, ang, lw);
    // mandala atrofida nuqtali halqa
    for (let i = 0; i < 36; i++) {
      const a = (i / 36) * Math.PI * 2;
      ctx.beginPath(); ctx.arc(c.x + Math.cos(a) * R * 1.42, c.y + Math.sin(a) * R * 1.42, lw * 0.9, 0, Math.PI * 2); ctx.fill();
    }
    FINGERS.forEach(([tip, dip, pip, mcp]) => {
      this.#fingerBands(ctx, P(mcp), P(pip), P(dip), lw);
      const a = P(pip), b = P(dip);
      const an = Math.atan2(b.y - a.y, b.x - a.x);
      this.#leaf(ctx, (a.x + b.x) / 2, (a.y + b.y) / 2, g.handLen * 0.045, an - 0.7, false);
      this.#leaf(ctx, (a.x + b.x) / 2, (a.y + b.y) / 2, g.handLen * 0.045, an + 0.7, false);
      this.#tipCap(ctx, P(tip), P(dip));
    });
    this.#cuff(ctx, g, 1);
    this.#paisley(ctx, (P(0).x + c.x) / 2, (P(0).y + c.y) / 2, g.handLen * 0.11, ang + Math.PI / 2, lw);
  }

  #fingersOnly(ctx, g) {
    const { P, lw, handLen } = g;
    FINGERS.forEach(([tip, dip, pip, mcp], i) => {
      const t = P(tip), d = P(dip), p = P(pip), m = P(mcp);
      // barmoq uchi — yarim qalpoq (zamonaviy "finger tip")
      const x = t.x + (d.x - t.x) * 0.1, y = t.y + (d.y - t.y) * 0.1;
      const r = Math.hypot(t.x - d.x, t.y - d.y) * 0.4;
      const an = Math.atan2(t.y - d.y, t.x - d.x);
      ctx.beginPath(); ctx.ellipse(x, y, r, r * 0.85, an, -Math.PI / 2, Math.PI / 2); ctx.closePath(); ctx.fill();
      // o'rta falangada halqa va nuqta
      const q = this.#lerp(p, d, 0.5);
      const nx = -(d.y - p.y), ny = d.x - p.x, nl = Math.hypot(nx, ny) || 1, w = nl * 0.22;
      ctx.beginPath(); ctx.moveTo(q.x - nx / nl * w, q.y - ny / nl * w); ctx.lineTo(q.x + nx / nl * w, q.y + ny / nl * w); ctx.stroke();
      ctx.beginPath(); ctx.arc(q.x + (d.x - p.x) * 0.22, q.y + (d.y - p.y) * 0.22, lw * 1.2, 0, Math.PI * 2); ctx.fill();
      // proksimal falangada kichik barg juftligi
      if (i > 0) {
        const r2 = this.#lerp(m, p, 0.55), a2 = Math.atan2(p.y - m.y, p.x - m.x);
        this.#leaf(ctx, r2.x, r2.y, handLen * 0.05, a2 - 0.6);
        this.#leaf(ctx, r2.x, r2.y, handLen * 0.05, a2 + 0.6);
      }
    });
  }

  #cuffChain(ctx, g) {
    const { P, lw, handLen } = g;
    this.#cuff(ctx, g, 0.9);
    const ring = this.#lerp(P(9), P(10), 0.45);
    // bilaguzukdan o'rta barmoq uzugigacha nuqtali "zanjir"
    const a = g.wrist, b = ring;
    for (let t = 0.06; t < 0.97; t += 0.045) {
      const q = this.#lerp(a, b, t);
      ctx.beginPath(); ctx.arc(q.x, q.y, lw * (Math.abs(t - 0.5) < 0.08 ? 0.5 : 0.9), 0, Math.PI * 2); ctx.fill();
    }
    const centre = this.#lerp(a, b, 0.5);
    this.#flower(ctx, centre.x, centre.y, handLen * 0.08, g.ang, lw, 8);
    // uzuk
    const nx = -(P(10).y - P(9).y), ny = P(10).x - P(9).x, nl = Math.hypot(nx, ny) || 1, w = nl * 0.26;
    for (const off of [-0.06, 0.06]) {
      const q = this.#lerp(P(9), P(10), 0.45 + off);
      ctx.beginPath(); ctx.moveTo(q.x - nx / nl * w, q.y - ny / nl * w); ctx.lineTo(q.x + nx / nl * w, q.y + ny / nl * w); ctx.stroke();
    }
    this.#tipCap(ctx, P(12), P(11));
  }

  #geo(ctx, g) {
    const { P, c, ang, lw, handLen } = g;
    // kaft markazida romb ichida romb, burchaklarida nuqtalar
    const rh = (s) => {
      ctx.save(); ctx.translate(c.x, c.y); ctx.rotate(ang);
      ctx.beginPath(); ctx.moveTo(s, 0); ctx.lineTo(0, s * 0.62); ctx.lineTo(-s, 0); ctx.lineTo(0, -s * 0.62); ctx.closePath(); ctx.stroke();
      ctx.restore();
    };
    const S = handLen * 0.2;
    rh(S); rh(S * 0.7); rh(S * 0.4);
    ctx.save(); ctx.translate(c.x, c.y); ctx.rotate(ang);
    for (const [x, y] of [[S * 1.18, 0], [-S * 1.18, 0], [0, S * 0.76], [0, -S * 0.76]]) {
      ctx.beginPath(); ctx.arc(x, y, lw * 1.4, 0, Math.PI * 2); ctx.fill();
    }
    ctx.beginPath(); ctx.arc(0, 0, lw * 1.6, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
    // barmoqlarda uchburchaklar qatori va chiziqlar
    FINGERS.slice(1).forEach(([tip, dip, pip, mcp]) => {
      const m = P(mcp), p = P(pip), d = P(dip);
      const an = Math.atan2(p.y - m.y, p.x - m.x);
      const len = Math.hypot(p.x - m.x, p.y - m.y);
      for (let k = 0; k < 3; k++) {
        const q = this.#lerp(m, p, 0.25 + k * 0.22);
        ctx.save(); ctx.translate(q.x, q.y); ctx.rotate(an);
        const s = len * 0.11;
        ctx.beginPath(); ctx.moveTo(-s, -s); ctx.lineTo(s, 0); ctx.lineTo(-s, s); ctx.closePath();
        k === 1 ? ctx.fill() : ctx.stroke();
        ctx.restore();
      }
      const nx = -(d.y - p.y), ny = d.x - p.x, nl = Math.hypot(nx, ny) || 1, w = nl * 0.22;
      for (const tt of [0.3, 0.42]) {
        const q = this.#lerp(p, d, tt);
        ctx.beginPath(); ctx.moveTo(q.x - nx / nl * w, q.y - ny / nl * w); ctx.lineTo(q.x + nx / nl * w, q.y + ny / nl * w); ctx.stroke();
      }
      this.#tipCap(ctx, P(tip), P(dip));
    });
    this.#dotLine(ctx, P(0), this.#lerp(P(0), c, 0.6), lw);
  }

  #mandala(ctx, x, y, R, ang, lw) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(ang);
    ctx.beginPath(); ctx.arc(0, 0, R * 0.16, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(0, 0, R * 0.32, 0, Math.PI * 2); ctx.stroke();
    // 12 bargli gul
    for (let i = 0; i < 12; i++) {
      ctx.save();
      ctx.rotate((i / 12) * Math.PI * 2);
      ctx.beginPath();
      ctx.moveTo(R * 0.34, 0);
      ctx.quadraticCurveTo(R * 0.62, -R * 0.14, R * 0.8, 0);
      ctx.quadraticCurveTo(R * 0.62, R * 0.14, R * 0.34, 0);
      ctx.stroke();
      ctx.beginPath(); ctx.moveTo(R * 0.42, 0); ctx.lineTo(R * 0.66, 0); ctx.stroke();
      ctx.beginPath(); ctx.arc(R * 0.92, 0, lw * 1.1, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }
    ctx.beginPath(); ctx.arc(0, 0, R * 1.02, 0, Math.PI * 2); ctx.stroke();
    // tashqi to'lqin (scallop)
    for (let i = 0; i < 24; i++) {
      const a = (i / 24) * Math.PI * 2;
      ctx.beginPath();
      ctx.arc(Math.cos(a) * R * 1.1, Math.sin(a) * R * 1.1, R * 0.08, a - Math.PI / 2, a + Math.PI / 2);
      ctx.stroke();
    }
    ctx.restore();
  }

  #fingerBands(ctx, mcp, pip, dip, lw) {
    // Proksimal falangada uchta halqa + nuqtalar qatori
    const band = (a, b, t) => {
      const x = a.x + (b.x - a.x) * t, y = a.y + (b.y - a.y) * t;
      const nx = -(b.y - a.y), ny = b.x - a.x;
      const n = Math.hypot(nx, ny) || 1, w = n * 0.22;
      ctx.beginPath();
      ctx.moveTo(x - (nx / n) * w, y - (ny / n) * w);
      ctx.quadraticCurveTo(x + (b.x - a.x) * 0.06, y + (b.y - a.y) * 0.06, x + (nx / n) * w, y + (ny / n) * w);
      ctx.stroke();
    };
    [0.45, 0.55, 0.65].forEach((t) => band(mcp, pip, t));
    for (let t = 0.15; t < 0.9; t += 0.18) {
      ctx.beginPath();
      ctx.arc(pip.x + (dip.x - pip.x) * t, pip.y + (dip.y - pip.y) * t, lw * 0.9, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  #tipCap(ctx, tip, dip) {
    // Barmoq uchi — an'anaviy mehendi: uchidan birinchi bo'g'imgacha emas, faqat yostiqchasi
    const seg = Math.hypot(tip.x - dip.x, tip.y - dip.y);
    const x = tip.x + (dip.x - tip.x) * 0.24, y = tip.y + (dip.y - tip.y) * 0.24;
    const an = Math.atan2(tip.y - dip.y, tip.x - dip.x);
    ctx.beginPath();
    ctx.ellipse(x, y, seg * 0.22, seg * 0.2, an, 0, Math.PI * 2);
    ctx.globalAlpha = 0.7;
    ctx.fill();
    ctx.globalAlpha = 1;
    // ostida ingichka yoy
    const bx = tip.x + (dip.x - tip.x) * 0.62, by = tip.y + (dip.y - tip.y) * 0.62;
    ctx.beginPath();
    ctx.ellipse(bx, by, seg * 0.12, seg * 0.26, an, Math.PI * 0.6, Math.PI * 1.4);
    ctx.stroke();
  }

  #sun(ctx, x, y, R, lw) {
    ctx.beginPath(); ctx.arc(x, y, R * 0.4, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(x, y, lw * 1.4, 0, Math.PI * 2); ctx.fill();
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * Math.PI * 2, r1 = R * 0.55, r2 = R * (i % 2 ? 0.8 : 1);
      ctx.beginPath();
      ctx.moveTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1);
      ctx.lineTo(x + Math.cos(a) * r2, y + Math.sin(a) * r2);
      ctx.stroke();
    }
  }

  #dotLine(ctx, a, b, lw) {
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    for (let t = 0.1; t <= 0.95; t += 0.12) {
      ctx.beginPath();
      ctx.arc(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, lw * 1.3, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  #vine(ctx, pts, lw, size) {
    ctx.beginPath();
    ctx.moveTo(pts[0].x, pts[0].y);
    for (let i = 1; i < pts.length - 1; i++) {
      const mx = (pts[i].x + pts[i + 1].x) / 2, my = (pts[i].y + pts[i + 1].y) / 2;
      ctx.quadraticCurveTo(pts[i].x, pts[i].y, mx, my);
    }
    ctx.stroke();
    // barglar va gullar novda bo'ylab
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      const ang = Math.atan2(b.y - a.y, b.x - a.x);
      for (const t of [0.3, 0.7]) {
        const x = a.x + (b.x - a.x) * t, y = a.y + (b.y - a.y) * t;
        for (const side of [-1, 1]) {
          ctx.save();
          ctx.translate(x, y);
          ctx.rotate(ang + side * 0.9);
          const l = size * 0.09;
          ctx.beginPath();
          ctx.moveTo(0, 0);
          ctx.quadraticCurveTo(l * 0.5, -l * 0.35, l, 0);
          ctx.quadraticCurveTo(l * 0.5, l * 0.35, 0, 0);
          ctx.fill();
          ctx.restore();
        }
      }
      if (i === 1) {
        // katta gul kaft markazida
        ctx.save();
        ctx.translate(b.x, b.y);
        for (let k = 0; k < 6; k++) {
          ctx.rotate(Math.PI / 3);
          ctx.beginPath();
          ctx.ellipse(size * 0.08, 0, size * 0.07, size * 0.035, 0, 0, Math.PI * 2);
          ctx.stroke();
        }
        ctx.beginPath(); ctx.arc(0, 0, lw * 2, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
      }
    }
  }
}

registerNames([...SHELLAC, ...HENNA_COLORS]);
