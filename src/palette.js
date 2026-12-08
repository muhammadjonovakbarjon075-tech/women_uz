// Rang kutubxonasi + rang tahlili (k-means, teri ohangi, libosga mos garmoniya).

export const hex2rgb = (h) => {
  const n = parseInt(h.replace('#', ''), 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
};
export const rgb2hex = ([r, g, b]) =>
  '#' + [r, g, b].map((v) => Math.round(Math.min(1, Math.max(0, v)) * 255).toString(16).padStart(2, '0')).join('');

// level = sanoatdagi xalqaro daraja/ton belgisi (taxminiy, usta uchun yo'naltiruvchi)
// tone: 'warm' | 'cool' | 'neutral' — teri ohangi tavsiyasi uchun
// Hex — rangning suratdagi o'rtacha ko'rinishi (namuna tutami emas): render shu yorug'likka moslanadi.
export const HAIR = [
  { name: 'Ko\'mir qora', hex: '#1b1714', level: '1.0', tone: 'neutral' },
  { name: 'Achchiq shokolad', hex: '#3a241b', level: '4.0', tone: 'neutral' },
  { name: 'Kashtan', hex: '#5a3322', level: '5.4', tone: 'warm' },
  { name: 'Mis', hex: '#9a4a26', level: '7.44', tone: 'warm' },
  { name: 'Asal blond', hex: '#a87a4c', level: '8.3', tone: 'warm' },
  { name: 'Shampan', hex: '#cdb894', level: '9.31', tone: 'warm' },
  { name: 'Platina', hex: '#ddd7cb', level: '10.1', tone: 'cool' },
  { name: 'Kul blond', hex: '#a39a8c', level: '8.1', tone: 'cool' },
  { name: 'Anor', hex: '#5e1a26', level: '5.62', tone: 'cool' },
  { name: 'Atirgul oltin', hex: '#c4928a', level: '9.26', tone: 'warm' },
  { name: 'Lavanda', hex: '#9a88c0', level: 'Pastel', tone: 'cool' },
  { name: 'Tungi moviy', hex: '#253a66', level: 'Fashion', tone: 'cool' },
  { name: 'Mokko', hex: '#5b4033', level: '5.75', tone: 'neutral' },
  { name: 'Karamel', hex: '#94623a', level: '7.3', tone: 'warm' },
  { name: 'Kul jigarrang', hex: '#6b5b50', level: '6.1', tone: 'cool' },
  { name: 'Bej blond', hex: '#b9a07e', level: '9.13', tone: 'neutral' },
  { name: 'Shokoladli gilos', hex: '#4a1f1e', level: '4.65', tone: 'cool' },
];

export const LIPS = [
  { name: 'Nude', hex: '#b9796a', tone: 'warm' },
  { name: 'Choy atirgul', hex: '#c0646f', tone: 'cool' },
  { name: 'Klassik qizil', hex: '#b3121f', tone: 'cool' },
  { name: 'Marjon', hex: '#e0533f', tone: 'warm' },
  { name: 'Gilos', hex: '#7e0f2b', tone: 'cool' },
  { name: 'O\'rik', hex: '#d9825b', tone: 'warm' },
  { name: 'Olxo\'ri', hex: '#5b1d3a', tone: 'cool' },
  { name: 'Terrakota', hex: '#9a4130', tone: 'warm' },
  { name: 'Changli atirgul', hex: '#b06a72', tone: 'cool' },
  { name: 'Mokko nude', hex: '#8e5a4c', tone: 'warm' },
  { name: 'Pion', hex: '#c8457a', tone: 'cool' },
  { name: 'Vino', hex: '#5e1424', tone: 'cool' },
];

export const BROWS = [
  { name: 'Grafit', hex: '#2a2422' },
  { name: 'Qora qahva', hex: '#3b2a22' },
  { name: 'Taupe', hex: '#6b5a4e' },
  { name: 'Kul jigarrang', hex: '#5a4a40' },
  { name: 'Asal', hex: '#8a6646' },
  { name: 'Sovuq jigarrang', hex: '#4a3a33' },
  { name: 'Sutli shokolad', hex: '#6e4b36' },
];

/** RGB massividan k ta asosiy rang (k-means++). pixels: [[r,g,b],...] 0..1 */
export function kmeans(pixels, k = 5, iters = 12) {
  if (pixels.length === 0) return [];
  const d2 = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2;
  const centers = [pixels[Math.floor(Math.random() * pixels.length)]];
  while (centers.length < k) {
    const dist = pixels.map((p) => Math.min(...centers.map((c) => d2(p, c))));
    const sum = dist.reduce((a, b) => a + b, 0);
    let r = Math.random() * sum, i = 0;
    while (r > dist[i] && i < dist.length - 1) r -= dist[i++];
    centers.push(pixels[i]);
  }
  let counts = new Array(k).fill(0);
  for (let it = 0; it < iters; it++) {
    const acc = centers.map(() => [0, 0, 0]);
    counts = new Array(k).fill(0);
    for (const p of pixels) {
      let best = 0, bd = Infinity;
      centers.forEach((c, j) => { const d = d2(p, c); if (d < bd) { bd = d; best = j; } });
      acc[best][0] += p[0]; acc[best][1] += p[1]; acc[best][2] += p[2]; counts[best]++;
    }
    centers.forEach((c, j) => { if (counts[j]) centers[j] = acc[j].map((v) => v / counts[j]); });
  }
  return centers
    .map((c, j) => ({ rgb: c, weight: counts[j] / pixels.length }))
    .filter((c) => c.weight > 0.02)
    .sort((a, b) => b.weight - a.weight);
}

/** Rasmdan namuna piksellar (bir xil, kichik o'lchamda) */
export function samplePixels(source, maxSide = 96) {
  const w0 = source.naturalWidth || source.videoWidth || source.width;
  const h0 = source.naturalHeight || source.videoHeight || source.height;
  const s = maxSide / Math.max(w0, h0);
  const c = document.createElement('canvas');
  c.width = Math.max(1, Math.round(w0 * s));
  c.height = Math.max(1, Math.round(h0 * s));
  const ctx = c.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(source, 0, 0, c.width, c.height);
  const d = ctx.getImageData(0, 0, c.width, c.height).data;
  const px = [];
  for (let i = 0; i < d.length; i += 4) px.push([d[i] / 255, d[i + 1] / 255, d[i + 2] / 255]);
  return px;
}

export function rgb2hsl([r, g, b]) {
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
  let h = 0, s = 0;
  const l = (mx + mn) / 2;
  if (mx !== mn) {
    const d = mx - mn;
    s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
    h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    h /= 6;
  }
  return [h, s, l];
}
export function hsl2rgb([h, s, l]) {
  if (s === 0) return [l, l, l];
  const f = (p, q, t) => {
    if (t < 0) t += 1; if (t > 1) t -= 1;
    if (t < 1 / 6) return p + (q - p) * 6 * t;
    if (t < 1 / 2) return q;
    if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6;
    return p;
  };
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q;
  return [f(p, q, h + 1 / 3), f(p, q, h), f(p, q, h - 1 / 3)];
}

/**
 * Teri ohangi (undertone) — evristik baho.
 * Iliq teri: qizil-sariq (R-B katta), sovuq: pushti-ko'kish.
 * Bu tibbiy aniqlik emas — kosmetik tavsiya uchun yo'naltiruvchi.
 */
export function undertone([r, g, b]) {
  const sum = r + g + b || 1;
  const warmth = (r - b) / sum;          // ~0.12..0.30
  const yellow = (g - b) / sum;          // sarg'ishlik
  const score = warmth * 0.6 + yellow * 1.4;
  if (score > 0.19) return 'warm';
  if (score < 0.13) return 'cool';
  return 'neutral';
}

/**
 * Libos garmoniyasi: kiyim rangiga qarab lab va soch uchun mos ranglar.
 * Rang nazariyasi: lab — kiyim bilan analog yoki to'yingan aksent,
 * soch — kiyimga komplementar issiqlikdagi tabiiy ton.
 */
export function outfitHarmony(outfitRgb) {
  const [h, s, l] = rgb2hsl(outfitRgb);
  const neutral = s < 0.18;
  const lipHue = neutral ? 0.98 : (h + 0.94) % 1;        // analog, biroz qizilga
  const lip = hsl2rgb([lipHue, neutral ? 0.7 : Math.min(0.85, s + 0.25), l > 0.6 ? 0.42 : 0.36]);
  const warmOutfit = h < 0.17 || h > 0.9;
  const hair = warmOutfit ? hex2rgb('#3b2219') : hex2rgb('#c08a4e');
  const accent = hsl2rgb([(h + 0.5) % 1, Math.min(0.6, s), 0.55]); // komplementar — ombre uchiga
  return { lip, hair, accent, neutral };
}
