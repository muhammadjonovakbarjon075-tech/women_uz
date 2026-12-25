// Yuz nuqtalaridan lab va qosh niqoblarini chizadi.
// R kanal = lab, G kanal = qosh (B kanalga xina chiziladi — handart.js).
//
// Qosh "stiker" bo'lib ko'rinmasligi uchun haqiqiy permanent makiyaj (PMU) qoidalari asosida quriladi:
//  * shakl qoshning o'z o'rta chizig'idan hisoblanadi (bosh -> egilish nuqtasi -> dum);
//  * pudra (ombre): boshi juda och va xira, dumiga qarab to'q va aniq;
//  * mikroblading: o'sish yo'nalishidagi ingichka tukchalar (boshida tikka, dumida yotiq, "archa" naqshi);
//  * laminatsiya: tuklar yuqoriga taralgan, yumshoq, "paxmoq" ko'rinish.

// MediaPipe Face Mesh indekslari
const LIPS_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185];
// Yuz konturi — qosh dumi yuzdan tashqariga (soch yoki fonga) chiqib ketmasin
const FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109];
const LIPS_INNER = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191];
// Qosh: boshidan (burun tomoni) dumiga qarab — yuqori va pastki chiziqlar
const BROWS = [
  { up: [107, 66, 105, 63, 70], lo: [55, 65, 52, 53, 46], seed: 11 },
  { up: [336, 296, 334, 293, 300], lo: [285, 295, 282, 283, 276], seed: 23 },
];

export const BROW_SHAPES = {
  natural: 'Tabiiy',
  arch: 'Yumshoq arka',
  straight: 'Koreyscha',
  fox: 'Lisa',
  bold: 'Qalin',
  soft: 'Nozik',
  round: 'Yumaloq',
  high: 'Baland arka',
  angled: 'Burchakli',
  feather: 'Patsimon',
};
export const BROW_TECHS = {
  powder: 'Pudra',
  micro: 'Mikroblading',
  combo: 'Kombinatsiya',
  lami: 'Laminatsiya',
};

const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// Shakl parametrlari: qalinlik koeffitsienti, dumning ingichkalashi, ko'tarish funksiyasi (wb birligida)
const SHAPES = {
  natural: { k: 1.0, tail: 0.38, lift: () => 0 },
  arch: { k: 0.95, tail: 0.3, lift: (s) => (s < 0.64 ? Math.sin((s / 0.64) * Math.PI / 2) * 0.5 : 0.5 - ((s - 0.64) / 0.36) * 0.75) },
  straight: { k: 1.08, tail: 0.62, straight: true, lift: (s) => s * 0.08 },
  fox: { k: 0.86, tail: 0.24, lift: (s) => smooth(0.3, 1, s) * 0.95 },
  bold: { k: 1.32, tail: 0.5, lift: (s) => (s < 0.62 ? s * 0.25 : 0.155 - (s - 0.62) * 0.3) },
  soft: { k: 0.82, tail: 0.32, lift: () => 0 },
  round: { k: 1.0, tail: 0.36, lift: (s) => Math.sin(s * Math.PI) * 0.42 - s * 0.08 },
  high: { k: 0.92, tail: 0.28, lift: (s) => (s < 0.6 ? Math.sin((s / 0.6) * Math.PI / 2) * 0.78 : 0.78 - ((s - 0.6) / 0.4) * 0.95) },
  angled: { k: 1.04, tail: 0.3, lift: (s) => (s < 0.66 ? (s / 0.66) * 0.62 : 0.62 - ((s - 0.66) / 0.34) * 0.9) },
  feather: { k: 1.14, tail: 0.46, lift: (s) => s * 0.12 },
};

function rng(seed) {
  return () => {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Bitta qosh geometriyasi: o'rta chiziq, qalinlik va tanlangan shakl bo'yicha qayta quriladi.
 * s — boshidan dumgacha 0..1, v — pastki chekka (-1) dan yuqori chekka (+1) gacha.
 */
export function browGeometry(upPts, loPts, upDir, shapeKey) {
  const shape = SHAPES[shapeKey] ?? SHAPES.natural;
  const mid = upPts.map((p, i) => [(p[0] + loPts[i][0]) / 2, (p[1] + loPts[i][1]) / 2]);
  const thick = upPts.map((p, i) => Math.hypot(p[0] - loPts[i][0], p[1] - loPts[i][1]));
  const H = mid[0], T = mid[mid.length - 1];
  const L = Math.hypot(T[0] - H[0], T[1] - H[1]) || 1;
  const u = [(T[0] - H[0]) / L, (T[1] - H[1]) / L];
  let n = [u[1], -u[0]];
  if (n[0] * upDir[0] + n[1] * upDir[1] < 0) n = [-n[0], -n[1]];
  const wb = Math.min(L * 0.26, Math.max(L * 0.13, (thick[0] + thick[1] + thick[2]) / 3));

  // asl o'rta chiziq: (s, balandlik)
  const loc = mid.map((p) => [((p[0] - H[0]) * u[0] + (p[1] - H[1]) * u[1]) / L, (p[0] - H[0]) * n[0] + (p[1] - H[1]) * n[1]]);
  const hAt = (s) => {
    for (let i = 0; i < loc.length - 1; i++) {
      const [s0, h0] = loc[i], [s1, h1] = loc[i + 1];
      if (s <= s1 || i === loc.length - 2) {
        const t = Math.min(1, Math.max(0, (s - s0) / ((s1 - s0) || 1)));
        return h0 + (h1 - h0) * t * t * (3 - 2 * t);
      }
    }
    return 0;
  };
  const N = 28;
  const pts = [];
  const hTail = loc[loc.length - 1][1];
  const hArch = Math.max(...loc.map((p) => p[1]));
  for (let i = 0; i <= N; i++) {
    const s = i / N;
    let h = hAt(s);
    if (shape.straight) {
      // to'g'ri chiziq qoshning o'rtacha balandligidan o'tadi (tabiiy tuklar ostida qolib ketmasin)
      const line = loc[0][1] + (hTail + wb * 0.5 - loc[0][1]) * s;
      h = h * 0.25 + (line + Math.max(0, hArch - (loc[0][1] + hTail) / 2) * 0.6) * 0.75;
    }
    h += shape.lift(s) * wb;
    const head = 0.7 + 0.3 * smooth(0, 0.14, s);
    const taper = 1 - (1 - shape.tail) * Math.pow(smooth(0.5, 1, s), 1.15);
    pts.push({ h, w: wb * shape.k * head * taper });
  }
  for (let pass = 0; pass < 2; pass++) {
    const hs = pts.map((p, i) => (i === 0 || i === N ? p.h : (pts[i - 1].h + p.h * 2 + pts[i + 1].h) / 4));
    pts.forEach((p, i) => (p.h = hs[i]));
  }
  const at = (s) => {
    const f = Math.min(N, Math.max(0, s * N));
    const i = Math.min(N - 1, Math.floor(f)), t = f - i;
    return { h: pts[i].h + (pts[i + 1].h - pts[i].h) * t, w: pts[i].w + (pts[i + 1].w - pts[i].w) * t };
  };
  const P = (s, v) => {
    const { h, w } = at(s);
    const off = h + (v > 0 ? v * w * 0.55 : v * w * 0.45);
    return [H[0] + u[0] * s * L + n[0] * off, H[1] + u[1] * s * L + n[1] * off];
  };
  const tangent = (s) => {
    const a = P(Math.max(0, s - 0.03), 0), b = P(Math.min(1, s + 0.03), 0);
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    return [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
  };
  return { P, widthAt: (s) => at(s).w, tangent, H, T, L, n, wb };
}

export class FeatureMasks {
  constructor(w = 512, h = 384) {
    this.canvas = document.createElement('canvas');
    this.ctx = this.canvas.getContext('2d', { willReadFrequently: false });
    this.resize(w, h);
  }

  resize(w, h) {
    if (this.canvas.width === w && this.canvas.height === h) return;
    this.canvas.width = w;
    this.canvas.height = h;
  }

  /**
   * @param {Array<{x:number,y:number}>|null} lm normallashgan nuqtalar
   * @param {{ browShape?: string, browTech?: string }} opts
   */
  draw(lm, opts = {}) {
    const { ctx, canvas } = this;
    const W = canvas.width, H = canvas.height;
    ctx.globalCompositeOperation = 'source-over';
    ctx.filter = 'none';
    ctx.globalAlpha = 1;
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, W, H);
    if (!lm) return;

    const P = (i) => [lm[i].x * W, lm[i].y * H];
    const faceW = Math.hypot(P(234)[0] - P(454)[0], P(234)[1] - P(454)[1]);
    const path = (idx) => {
      ctx.beginPath();
      idx.forEach((i, k) => { const [x, y] = P(i); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); });
      ctx.closePath();
    };

    // ---- Lab (R): aniq, lekin yumshoq kontur ----
    ctx.filter = `blur(${Math.max(0.8, faceW * 0.0055)}px)`;
    ctx.fillStyle = '#f00';
    path(LIPS_OUTER);
    ctx.fill();
    ctx.globalCompositeOperation = 'destination-out';
    path(LIPS_INNER);
    ctx.fill();
    ctx.globalCompositeOperation = 'lighter';
    ctx.filter = 'none';

    // ---- Qosh (G) ----
    const top = P(10), chin = P(152);
    const upDir = [top[0] - chin[0], top[1] - chin[1]];
    ctx.save();
    path(FACE_OVAL);
    ctx.clip();
    for (const b of BROWS) {
      const g = browGeometry(b.up.map(P), b.lo.map(P), upDir, opts.browShape);
      this.#brow(g, opts.browTech ?? 'powder', opts.browShape, b.seed);
    }
    ctx.restore();
    ctx.filter = 'none';
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
  }

  #outline(g, grow = 1, growTop = grow) {
    const { ctx } = this;
    const M = 40;
    ctx.beginPath();
    for (let i = 0; i <= M; i++) { const [x, y] = g.P(i / M, growTop); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
    for (let i = M; i >= 0; i--) { const [x, y] = g.P(i / M, -grow); ctx.lineTo(x, y); }
    ctx.closePath();
  }

  // Pudra: boshidan dumiga qarab quyuqlashadigan gradient
  #fill(g, stops, blurK) {
    const { ctx } = this;
    const grad = ctx.createLinearGradient(g.H[0], g.H[1], g.T[0], g.T[1]);
    for (const [o, a] of stops) grad.addColorStop(o, `rgba(0,255,0,${a})`);
    ctx.filter = `blur(${Math.max(0.6, g.wb * blurK)}px)`;
    ctx.fillStyle = grad;
    this.#outline(g);
    ctx.fill();
  }

  #strokes(g, seed, { count, from = 0, to = 1, alpha = 0.85, lami = false, fadeOut = 1 }) {
    const { ctx } = this;
    const R = rng(seed);
    const lw = Math.max(0.7, g.wb * 0.075);
    ctx.save();
    this.#outline(g, lami ? 1.15 : 1.05, lami ? 1.45 : 1.05);
    ctx.clip();
    ctx.filter = `blur(${Math.max(0.25, lw * 0.3)}px)`;
    ctx.lineCap = 'round';
    for (let k = 0; k < count; k++) {
      const s = from + (to - from) * Math.min(0.995, (k + R() * 0.8) / count);
      const v = R() * 1.7 - 0.85;
      const w = g.widthAt(s);
      const t = g.tangent(s);
      const nn = [-t[1], t[0]];
      const n = nn[0] * g.n[0] + nn[1] * g.n[1] > 0 ? nn : [-nn[0], -nn[1]];
      // o'sish burchagi: boshida deyarli tikka, dumiga qarab yotiq; yuqori qatorda dum pastga qaraydi
      let th;
      if (lami) th = (82 - 32 * s) * Math.PI / 180;
      else {
        th = (78 - 66 * smooth(0, 0.62, s)) * Math.PI / 180;
        if (s > 0.38 && v > 0.15) th = -(8 + 10 * s) * Math.PI / 180;
      }
      th += (R() - 0.5) * 0.22;
      const dir = [t[0] * Math.cos(th) + n[0] * Math.sin(th), t[1] * Math.cos(th) + n[1] * Math.sin(th)];
      const len = lami ? w * (1.05 + R() * 0.45) : w * 0.95 + (g.L * 0.11 - w * 0.95) * smooth(0.25, 0.85, s) * (0.7 + R() * 0.4);
      const c = g.P(s, v);
      const back = v > 0 ? 0.65 : 0.35;
      const x0 = c[0] - dir[0] * len * back, y0 = c[1] - dir[1] * len * back;
      const x1 = x0 + dir[0] * len, y1 = y0 + dir[1] * len;
      const bend = len * 0.12;                      // tuklar tekis emas, dum tomonga egiladi
      const cx = (x0 + x1) / 2 + t[0] * bend, cy = (y0 + y1) / 2 + t[1] * bend;
      const fade = s > fadeOut ? Math.max(0, 1 - (s - fadeOut) / 0.15) : 1;
      ctx.strokeStyle = `rgba(0,255,0,${(alpha * (0.6 + R() * 0.4) * fade).toFixed(3)})`;
      ctx.lineWidth = lw * (0.8 + R() * 0.45);
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.quadraticCurveTo(cx, cy, x1, y1);
      ctx.stroke();
    }
    ctx.restore();
  }

  #brow(g, tech, shape, seed) {
    const soft = shape === 'soft' ? 1.6 : 1;
    if (tech === 'micro') {
      this.#fill(g, [[0, 0.03], [0.4, 0.14], [1, 0.2]], 0.2 * soft);   // yengil soya — tuklar orasidagi teri
      this.#strokes(g, seed, { count: 46, alpha: 0.9 });
    } else if (tech === 'combo') {
      this.#strokes(g, seed, { count: 26, from: 0, to: 0.55, alpha: 0.85, fadeOut: 0.45 });
      this.#fill(g, [[0, 0.04], [0.3, 0.12], [0.62, 0.7], [1, 0.88]], 0.16 * soft);
    } else if (tech === 'lami') {
      this.#fill(g, [[0, 0.05], [0.5, 0.2], [1, 0.24]], 0.22 * soft);
      this.#strokes(g, seed + 7, { count: 70, alpha: 0.45, lami: true });
    } else {
      this.#fill(g, [[0, 0.14], [0.2, 0.55], [0.5, 0.88], [1, 0.92]], 0.16 * soft);
    }
  }
}
