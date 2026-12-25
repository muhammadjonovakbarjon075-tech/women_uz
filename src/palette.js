// Rang kutubxonasi + rang tahlili (k-means, teri ohangi, libosga mos garmoniya).
import { registerNames } from './i18n.js';

export const hex2rgb = (h) => {
  const n = parseInt(h.replace('#', ''), 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
};
export const rgb2hex = ([r, g, b]) =>
  '#' + [r, g, b].map((v) => Math.round(Math.min(1, Math.max(0, v)) * 255).toString(16).padStart(2, '0')).join('');

// level = sanoatdagi xalqaro daraja/ton belgisi (taxminiy, usta uchun yo'naltiruvchi)
// tone: 'warm' | 'cool' | 'neutral' — teri ohangi tavsiyasi uchun
// Hex — rangning suratdagi o'rtacha ko'rinishi (namuna tutami emas): render shu yorug'likka moslanadi.
// fam — oila (filtr uchun), ru — ruscha nom (i18n.registerNames orqali qo'shiladi).
const H = (name, ru, hex, level, tone, fam) => ({ name, ru, hex, level, tone, fam });
export const HAIR_FAMS = ['brown', 'blond', 'red', 'ash', 'fashion'];
export const HAIR = [
  H('Ko\'mir qora', null, '#1b1714', '1.0', 'neutral', 'brown'),
  H('Achchiq shokolad', null, '#3a241b', '4.0', 'neutral', 'brown'),
  H('Kashtan', null, '#5a3322', '5.4', 'warm', 'brown'),
  H('Mis', null, '#9a4a26', '7.44', 'warm', 'red'),
  H('Asal blond', null, '#a87a4c', '8.3', 'warm', 'blond'),
  H('Shampan', null, '#cdb894', '9.31', 'warm', 'blond'),
  H('Platina', null, '#ddd7cb', '10.1', 'cool', 'blond'),
  H('Kul blond', null, '#a39a8c', '8.1', 'cool', 'ash'),
  H('Anor', null, '#5e1a26', '5.62', 'cool', 'red'),
  H('Atirgul oltin', null, '#c4928a', '9.26', 'warm', 'blond'),
  H('Lavanda', null, '#9a88c0', 'Pastel', 'cool', 'fashion'),
  H('Tungi moviy', null, '#253a66', 'Fashion', 'cool', 'fashion'),
  H('Mokko', null, '#5b4033', '5.75', 'neutral', 'brown'),
  H('Karamel', null, '#94623a', '7.3', 'warm', 'brown'),
  H('Kul jigarrang', null, '#6b5b50', '6.1', 'cool', 'ash'),
  H('Bej blond', null, '#b9a07e', '9.13', 'neutral', 'blond'),
  H('Shokoladli gilos', null, '#4a1f1e', '4.65', 'cool', 'red'),
  // --- qora va jigarrang
  H('Qora-ko\'kish', 'Иссиня-чёрный', '#141822', '1.1', 'cool', 'brown'),
  H('Qora-jigarrang', 'Чёрно-коричневый', '#2a1c16', '2.0', 'neutral', 'brown'),
  H('To\'q kashtan', 'Тёмный каштан', '#3e2618', '3.0', 'warm', 'brown'),
  H('Kakao', 'Какао', '#4b3022', '4.3', 'warm', 'brown'),
  H('Sovuq shokolad', 'Холодный шоколад', '#4a3830', '4.81', 'cool', 'brown'),
  H('Yong\'oq', 'Орех', '#5e3f2a', '5.3', 'warm', 'brown'),
  H('Fundiq', 'Лесной орех', '#6e4a30', '6.3', 'warm', 'brown'),
  H('Kapuchino', 'Капучино', '#6a4c3c', '6.7', 'neutral', 'brown'),
  H('Sutli kofe', 'Кофе с молоком', '#7a5a42', '6.73', 'neutral', 'brown'),
  H('Dolchin', 'Корица', '#7c4528', '6.34', 'warm', 'brown'),
  H('Toffi', 'Тоффи', '#8a5a36', '7.73', 'warm', 'brown'),
  // --- blond
  H('Karamel blond', 'Карамельный блонд', '#a8743e', '8.34', 'warm', 'blond'),
  H('Bug\'doy', 'Пшеничный', '#b89058', '8.03', 'warm', 'blond'),
  H('Oltin blond', 'Золотистый блонд', '#b98a4a', '8.33', 'warm', 'blond'),
  H('Qum blond', 'Песочный блонд', '#b59e7a', '8.13', 'neutral', 'blond'),
  H('Quyoshli blond', 'Солнечный блонд', '#c8a66e', '9.3', 'warm', 'blond'),
  H('Sutli blond', 'Молочный блонд', '#d2c2a6', '10.32', 'neutral', 'blond'),
  H('Vanil', 'Ваниль', '#d6c4a0', '10.03', 'warm', 'blond'),
  H('Marvarid blond', 'Жемчужный блонд', '#cfc3b0', '10.21', 'cool', 'blond'),
  H('Skandinav blond', 'Скандинавский блонд', '#e2dccf', '11.0', 'cool', 'blond'),
  H('Muzli blond', 'Ледяной блонд', '#dcd8d0', '12.1', 'cool', 'blond'),
  // --- qizil va mis
  H('Zanjabil', 'Имбирный', '#b5582c', '8.44', 'warm', 'red'),
  H('Olovrang', 'Огненно-медный', '#a63c1e', '7.46', 'warm', 'red'),
  H('Qizil mis', 'Красная медь', '#8a2f1c', '6.46', 'warm', 'red'),
  H('Kashtan-mis', 'Медный каштан', '#6e3220', '6.4', 'warm', 'red'),
  H('Olovli qizil', 'Огненно-красный', '#9e1a1a', '7.66', 'warm', 'red'),
  H('Gilos qizil', 'Вишнёво-красный', '#6a1622', '5.66', 'cool', 'red'),
  H('Mahagoni', 'Махагон', '#5a2420', '5.5', 'cool', 'red'),
  H('Burgundiya', 'Бургунди', '#4e1424', '4.65', 'cool', 'red'),
  H('Pushti jigarrang', 'Розово-коричневый', '#7a5050', '6.52', 'cool', 'red'),
  // --- kul va sovuq
  H('Grafit kul', 'Графитовый', '#4a4642', '5.1', 'cool', 'ash'),
  H('Kul qahva', 'Пепельный кофе', '#5e5248', '6.1', 'cool', 'ash'),
  H('Kul taupe', 'Пепельный тауп', '#7a6c60', '7.12', 'cool', 'ash'),
  H('Tutun', 'Дымчатый', '#7e7870', '7.1', 'cool', 'ash'),
  H('Marvarid kul', 'Жемчужно-пепельный', '#9c968e', '8.11', 'cool', 'ash'),
  H('Sovuq bej', 'Холодный беж', '#a89a88', '8.21', 'cool', 'ash'),
  H('Kumush', 'Серебро', '#b8b8b6', 'Pastel', 'cool', 'ash'),
  H('Kulrang', 'Серый', '#8a8a8c', 'Fashion', 'cool', 'ash'),
  // --- fashion va pastel
  H('Pushti pastel', 'Розовая пастель', '#d8a0b0', 'Pastel', 'cool', 'fashion'),
  H('Shaftoli', 'Персик', '#e0a080', 'Pastel', 'warm', 'fashion'),
  H('Kumush lavanda', 'Серебристая лаванда', '#b8b0c8', 'Pastel', 'cool', 'fashion'),
  H('Ko\'k pastel', 'Голубая пастель', '#9ab4d0', 'Pastel', 'cool', 'fashion'),
  H('Yalpiz', 'Мятный', '#8ab8a8', 'Pastel', 'cool', 'fashion'),
  H('Atirgul pushti', 'Ярко-розовый', '#c06080', 'Fashion', 'cool', 'fashion'),
  H('Qizil-pushti', 'Маджента', '#a02a6a', 'Fashion', 'cool', 'fashion'),
  H('Binafsha', 'Фиолетовый', '#6a3a8a', 'Fashion', 'cool', 'fashion'),
  H('Siyohrang', 'Чернильный', '#4a2a6a', 'Fashion', 'cool', 'fashion'),
  H('Firuza', 'Бирюза', '#2f8a8a', 'Fashion', 'cool', 'fashion'),
  H('Zumrad', 'Изумруд', '#1f5a46', 'Fashion', 'cool', 'fashion'),
  H('Olov apelsin', 'Огненный оранжевый', '#c85a20', 'Fashion', 'warm', 'fashion'),
];

const L = (name, ru, hex, tone, fam) => ({ name, ru, hex, tone, fam });
export const LIP_FAMS = ['nude', 'pink', 'red', 'berry', 'coral'];
export const LIPS = [
  L('Nude', null, '#b9796a', 'warm', 'nude'),
  L('Choy atirgul', null, '#c0646f', 'cool', 'pink'),
  L('Klassik qizil', null, '#b3121f', 'cool', 'red'),
  L('Marjon', null, '#e0533f', 'warm', 'coral'),
  L('Gilos', null, '#7e0f2b', 'cool', 'berry'),
  L('O\'rik', null, '#d9825b', 'warm', 'coral'),
  L('Olxo\'ri', null, '#5b1d3a', 'cool', 'berry'),
  L('Terrakota', null, '#9a4130', 'warm', 'coral'),
  L('Changli atirgul', null, '#b06a72', 'cool', 'pink'),
  L('Mokko nude', null, '#8e5a4c', 'warm', 'nude'),
  L('Pion', null, '#c8457a', 'cool', 'pink'),
  L('Vino', null, '#5e1424', 'cool', 'berry'),
  // --- nude
  L('Bej nude', 'Бежевый нюд', '#c08a78', 'warm', 'nude'),
  L('Qumli', 'Песочный', '#b8806c', 'warm', 'nude'),
  L('Karamel nude', 'Карамельный нюд', '#a86a52', 'warm', 'nude'),
  L('Toffi', null, '#a0624a', 'warm', 'nude'),
  L('Pushti nude', 'Розовый нюд', '#c48480', 'cool', 'nude'),
  L('Sovuq nude', 'Холодный нюд', '#b07a7a', 'cool', 'nude'),
  L('Dolchin', null, '#9a5a48', 'warm', 'nude'),
  L('Kofe', 'Кофе', '#7a4a3e', 'warm', 'nude'),
  L('Shokolad', 'Шоколад', '#6e3a30', 'warm', 'nude'),
  // --- pushti
  L('Pastel pushti', 'Пастельно-розовый', '#e0a0a8', 'cool', 'pink'),
  L('Saqich pushti', 'Бабл-гам', '#e27a9a', 'cool', 'pink'),
  L('Flamingo', 'Фламинго', '#e8687a', 'warm', 'pink'),
  L('Losos', 'Лососевый', '#e07a6e', 'warm', 'pink'),
  L('Barbi', 'Барби', '#d8527e', 'cool', 'pink'),
  L('Fuksiya', 'Фуксия', '#c0246a', 'cool', 'pink'),
  L('Malina', 'Малина', '#b02050', 'cool', 'pink'),
  L('Atirgul yog\'och', 'Розовое дерево', '#9a5a5e', 'cool', 'pink'),
  L('Binafsharang pushti', 'Лилово-розовый', '#a06478', 'cool', 'pink'),
  // --- qizil
  L('Mak', 'Маковый', '#e03030', 'warm', 'red'),
  L('Olov qizil', 'Огненно-красный', '#d0201e', 'warm', 'red'),
  L('Pomidor', 'Томатный', '#d23a28', 'warm', 'red'),
  L('G\'isht', 'Кирпичный', '#8a3226', 'warm', 'red'),
  L('Qirmizi', 'Малиново-красный', '#a00c24', 'cool', 'red'),
  L('Rubin', 'Рубин', '#9a0a2e', 'cool', 'red'),
  L('Kardinal', 'Кардинал', '#8a1020', 'cool', 'red'),
  // --- to'q (berry)
  L('Marsala', 'Марсала', '#7a2e36', 'warm', 'berry'),
  L('Bordo', null, '#6a1426', 'cool', 'berry'),
  L('Uzum', 'Виноград', '#5a2048', 'cool', 'berry'),
  L('Qora gilos', 'Чёрная вишня', '#4a0e1a', 'cool', 'berry'),
  L('Maymunjon', 'Ежевика', '#4a1430', 'cool', 'berry'),
  L('Baqlajon', 'Баклажан', '#3e1a2e', 'cool', 'berry'),
  // --- marjon va apelsin
  L('Shaftoli', null, '#e8906e', 'warm', 'coral'),
  L('Papaya', 'Папайя', '#e8805a', 'warm', 'coral'),
  L('Tarvuz', 'Арбуз', '#e8505e', 'warm', 'coral'),
  L('Mandarin', 'Мандарин', '#e86a3a', 'warm', 'coral'),
  L('Apelsin', 'Апельсин', '#e4572e', 'warm', 'coral'),
  L('Mis lab', 'Медный', '#b05a3a', 'warm', 'coral'),
];

const B = (name, ru, hex) => ({ name, ru, hex });
export const BROWS = [
  B('Grafit', null, '#2a2422'),
  B('Qora qahva', null, '#3b2a22'),
  B('Taupe', null, '#6b5a4e'),
  B('Kul jigarrang', null, '#5a4a40'),
  B('Asal', null, '#8a6646'),
  B('Sovuq jigarrang', null, '#4a3a33'),
  B('Sutli shokolad', null, '#6e4b36'),
  B('Qora', 'Чёрный', '#1c1817'),
  B('Qahva', 'Кофейный', '#4a3226'),
  B('Shokolad', null, '#4e3428'),
  B('Kashtan', null, '#5a3a28'),
  B('Mis', null, '#6e3e26'),
  B('Karamel', null, '#7e5a3c'),
  B('Kulrang qahva', 'Серо-кофейный', '#5e5650'),
  B('Sovuq taupe', 'Холодный тауп', '#74685e'),
  B('Och taupe', 'Светлый тауп', '#8e7c6c'),
  B('Kul blond', null, '#8a7e70'),
  B('Asal blond', null, '#9a7a56'),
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

registerNames([...HAIR, ...LIPS, ...BROWS]);
