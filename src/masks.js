// Yuz nuqtalaridan lab va qosh niqoblarini chizadi.
// R kanal = lab, G kanal = qosh. Niqob yumshoq qirrali (blur) — chegarasi tabiiy ko'rinadi.

// MediaPipe Face Mesh indekslari
const LIPS_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185];
const LIPS_INNER = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191];
// Qosh: yuqori chiziq + pastki chiziq (teskari) = yopiq kontur
const BROW_R_UP = [70, 63, 105, 66, 107];
const BROW_R_LO = [46, 53, 52, 65, 55];
const BROW_L_UP = [336, 296, 334, 293, 300];
const BROW_L_LO = [285, 295, 282, 283, 276];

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
   * @param {{ browShape: 'natural'|'bold'|'soft'|'arch', mouthOpenCut: boolean }} opts
   */
  draw(lm, opts) {
    const { ctx, canvas } = this;
    const W = canvas.width, H = canvas.height;
    ctx.globalCompositeOperation = 'source-over';
    ctx.filter = 'none';
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, W, H);
    if (!lm) return;

    const P = (i) => [lm[i].x * W, lm[i].y * H];
    // Yuz kattaligi — qosh qalinligi va blur'ni yuzga moslash uchun
    const faceW = Math.hypot(P(234)[0] - P(454)[0], P(234)[1] - P(454)[1]);
    const blur = Math.max(1, faceW * 0.012);

    const path = (idx) => {
      ctx.beginPath();
      idx.forEach((i, k) => { const [x, y] = P(i); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); });
      ctx.closePath();
    };

    // ---- Lab (R) ----
    ctx.filter = `blur(${blur}px)`;
    ctx.fillStyle = '#f00';
    path(LIPS_OUTER);
    ctx.fill();
    ctx.globalCompositeOperation = 'destination-out';
    path(LIPS_INNER);
    ctx.fill();
    ctx.globalCompositeOperation = 'lighter';

    // ---- Qosh (G) ----
    const shape = opts.browShape;
    for (const [up, lo] of [[BROW_R_UP, BROW_R_LO], [BROW_L_UP, BROW_L_LO]]) {
      const upPts = up.map(P);
      const loPts = lo.map(P);
      if (shape === 'arch') {
        // Arka: o'rta-tashqi nuqtalarni yuqoriga ko'tarish
        const lift = faceW * 0.012;
        [2, 3].forEach((k) => { upPts[k][1] -= lift * (k === 3 ? 1.2 : 0.8); loPts[k][1] -= lift * 0.6; });
      }
      ctx.beginPath();
      upPts.forEach(([x, y], k) => (k ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
      [...loPts].reverse().forEach(([x, y]) => ctx.lineTo(x, y));
      ctx.closePath();
      ctx.fillStyle = '#0f0';
      ctx.strokeStyle = '#0f0';
      ctx.lineJoin = 'round';
      ctx.filter = `blur(${blur * (shape === 'soft' ? 1.8 : 1.1)}px)`;
      ctx.fill();
      if (shape === 'bold') {
        ctx.lineWidth = faceW * 0.018;
        ctx.stroke();
      }
    }
    ctx.filter = 'none';
    ctx.globalCompositeOperation = 'source-over';
  }
}
