// QO'L SAN'ATI: shellac (gel-lak) tirnoq dizaynlari + xina (mehendi) naqshlari.
// Qo'lning 21 nuqtasidan har bir tirnoqning joyi, yo'nalishi va o'lchami hisoblanadi.
// Tirnoqlar alohida RGBA qatlamga, xina esa yuz niqobi kanvasining B kanaliga chiziladi
// (shaderda "multiply" bilan teriga singadi — xuddi haqiqiy xina kabi).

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
};

// Shellac kolleksiyasi
export const SHELLAC = [
  { name: 'Sut-pushti', hex: '#f3c9cf' },
  { name: 'Baleriná', hex: '#eab4bd' },
  { name: 'Changli atirgul', hex: '#c98a90' },
  { name: 'Klassik qizil', hex: '#b0101c' },
  { name: 'Bordo', hex: '#5a0f1e' },
  { name: 'Marjon', hex: '#ef6b57' },
  { name: 'Lilak', hex: '#c4a6dc' },
  { name: 'Shalfey', hex: '#a9b79b' },
  { name: 'Moviy tun', hex: '#1d2a52' },
  { name: 'Qora lak', hex: '#141114' },
  { name: 'Sut oq', hex: '#f7f3ee' },
  { name: 'Tilla', hex: '#c9a14e' },
];

export const HENNA_STYLES = { classic: 'Klassik', minimal: 'Minimal', vine: 'Gulpech' };
export const HENNA_COLORS = [
  { name: 'Yangi xina', hex: '#b5541f', mode: 0 },
  { name: 'Yetilgan xina', hex: '#6b2412', mode: 0 },
  { name: 'Qora xina', hex: '#2a1610', mode: 0 },
  { name: 'Oq xina', hex: '#ffffff', mode: 1 },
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
    ctx.filter = 'blur(0.5px)';
    for (const h of hands) {
      const P = (i) => ({ x: h.landmarks[i].x * W, y: h.landmarks[i].y * H });
      const w0 = P(0), m9 = P(9);
      const handLen = Math.hypot(m9.x - w0.x, m9.y - w0.y);
      if (handLen < 20) continue;
      const lw = Math.max(0.8, handLen * 0.012);
      ctx.lineWidth = lw;
      // Kaft markazi: bilak va barmoq asoslari orasida
      const base = [0, 5, 9, 13, 17].map(P);
      const c = { x: base.reduce((a, p) => a + p.x, 0) / 5, y: base.reduce((a, p) => a + p.y, 0) / 5 };
      const ang = Math.atan2(m9.y - w0.y, m9.x - w0.x);
      const R = handLen * 0.32;

      if (o.style === 'classic') {
        this.#mandala(ctx, c.x, c.y, R, ang, lw);
        FINGERS.forEach(([tip, dip, pip, mcp]) => {
          this.#fingerBands(ctx, P(mcp), P(pip), P(dip), lw);
          this.#tipCap(ctx, P(tip), P(dip));
        });
      } else if (o.style === 'minimal') {
        this.#sun(ctx, c.x, c.y, R * 0.45, lw);
        [[8, 5], [12, 9]].forEach(([tip, mcp]) => this.#dotLine(ctx, P(mcp), P(tip), lw));
        this.#dotLine(ctx, P(0), c, lw);
      } else {
        // Gulpech: bilakdan ko'rsatkich barmoqqacha diagonal gulli novda
        const pts = [P(0), c, P(5), P(6), P(7)];
        this.#vine(ctx, pts, lw, handLen);
        this.#tipCap(ctx, P(8), P(7));
      }
    }
    ctx.restore();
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
    // Barmoq uchini to'liq bo'yash — an'anaviy mehendi
    const x = tip.x + (dip.x - tip.x) * 0.15, y = tip.y + (dip.y - tip.y) * 0.15;
    const r = Math.hypot(tip.x - dip.x, tip.y - dip.y) * 0.42;
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * 0.85, Math.atan2(tip.y - dip.y, tip.x - dip.x), 0, Math.PI * 2);
    ctx.globalAlpha = 0.85;
    ctx.fill();
    ctx.globalAlpha = 1;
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
