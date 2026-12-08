// Salon qoidalari: xizmatlar, ish vaqti, bo'sh vaqtlarni hisoblash va portfolio fasonlari.
// Node (server/) va Python (pyserver/salon.py) bir xil qoidalardan foydalanadi — o'zgartirsangiz ikkalasini ham yangilang.

export const SERVICES = [
  { id: 'color', name: "Soch bo'yash", duration: 120 },
  { id: 'balayage', name: 'Balayage / airtouch', duration: 180 },
  { id: 'haircut', name: 'Soch kesish va turmak', duration: 60 },
  { id: 'brow_pmu', name: 'Qosh tatuaji (pudra, mikroblading)', duration: 120 },
  { id: 'brow_lami', name: 'Qosh laminatsiyasi', duration: 60 },
  { id: 'lips', name: 'Lab tatuaji', duration: 120 },
  { id: 'nails', name: 'Shellac manikyur', duration: 90 },
  { id: 'henna', name: 'Mehendi (xina)', duration: 60 },
];

// Portfolio: usta ishini qaysi bo'lim va fasonga biriktirishi mumkin (frontdagi kalitlar bilan bir xil)
export const STYLES = {
  hair: ['full', 'ombre', 'balayage', 'babylights', 'contour'],
  brow: ['natural', 'arch', 'straight', 'fox', 'bold', 'soft', 'powder', 'micro', 'combo', 'lami'],
  lip: ['matte', 'satin', 'gloss', 'plump'],
  nails: ['mono', 'french', 'ombre', 'chrome', 'cateye', 'glitter', 'marble', 'moon', 'foil'],
  henna: ['classic', 'arabic', 'bridal', 'fingers', 'cuff', 'geo', 'minimal', 'vine'],
};

const HHMM = /^([01]\d|2[0-3]):([0-5]\d)$/;
export const toMin = (hhmm) => { const [h, m] = String(hhmm).split(':').map(Number); return h * 60 + m; };
export const fromMin = (m) => `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;

/** Ish vaqti env'dan: WORK_START=09:00, WORK_END=20:00, SLOT_STEP=30 (daqiqa) */
export function workHours(env = process.env) {
  const start = HHMM.test(env.WORK_START ?? '') ? env.WORK_START : '09:00';
  const end = HHMM.test(env.WORK_END ?? '') ? env.WORK_END : '20:00';
  const step = [15, 20, 30, 60].includes(Number(env.SLOT_STEP)) ? Number(env.SLOT_STEP) : 30;
  return toMin(end) > toMin(start) ? { start, end, step } : { start: '09:00', end: '20:00', step };
}

export const isDate = (d) => /^\d{4}-\d{2}-\d{2}$/.test(String(d)) && !Number.isNaN(Date.parse(`${d}T00:00:00Z`))
  && new Date(`${d}T00:00:00Z`).toISOString().slice(0, 10) === d;
export const isTime = (t) => HHMM.test(String(t));

/** Toshkent vaqti (UTC+5): bugungi sana va hozirgi daqiqa */
export function tashkentNow(nowMs = Date.now()) {
  const d = new Date(nowMs + 5 * 3600_000);
  return { date: d.toISOString().slice(0, 10), minute: d.getUTCHours() * 60 + d.getUTCMinutes() };
}

export const addDays = (date, n) => new Date(Date.parse(`${date}T00:00:00Z`) + n * 86400_000).toISOString().slice(0, 10);

/**
 * Kunning barcha vaqtlari va holati.
 * busy: [{ time, duration }] — shu kundagi tasdiqlangan yozilishlar.
 * Natija: [{ time, free }] — "free" = shu vaqtdan boshlab xizmat to'liq sig'adi va hech kim bilan kesishmaydi.
 */
export function daySlots({ date, duration, busy, hours = workHours(), nowMs = Date.now() }) {
  const start = toMin(hours.start), end = toMin(hours.end), dur = Math.max(15, Number(duration) || 60);
  const now = tashkentNow(nowMs);
  const minStart = date === now.date ? now.minute + 30 : date < now.date ? Infinity : -1; // bugun: kamida 30 daqiqa oldin
  const ranges = busy.map((b) => { const s = toMin(b.time); return [s, s + Math.max(15, Number(b.duration) || 60)]; });
  const out = [];
  for (let t = start; t + dur <= end; t += hours.step) {
    const clash = ranges.some(([s, e]) => t < e && s < t + dur);
    out.push({ time: fromMin(t), free: !clash && t >= minStart });
  }
  return out;
}

export const serviceById = (id) => SERVICES.find((s) => s.id === id) ?? null;
