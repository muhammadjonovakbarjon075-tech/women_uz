// O'zbekcha formatlash. Brauzerlarning ko'pchiligida "uz-UZ" lokali to'liq emas
// (masalan Chromium "M11 29, Sun" qaytaradi), shuning uchun o'zimiz formatlaymiz.
const MONTHS = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'];
const MONTHS_SHORT = ['yan', 'fev', 'mar', 'apr', 'may', 'iyn', 'iyl', 'avg', 'sen', 'okt', 'noy', 'dek'];
const WEEKDAYS = ['yakshanba', 'dushanba', 'seshanba', 'chorshanba', 'payshanba', 'juma', 'shanba'];

const pad = (n) => String(n).padStart(2, '0');
const d = (t) => (t instanceof Date ? t : new Date(t));

export const fmtTime = (t) => { const x = d(t); return `${pad(x.getHours())}:${pad(x.getMinutes())}`; };
export const fmtDate = (t, { year = false, weekday = false, short = false } = {}) => {
  const x = d(t);
  let s = `${x.getDate()}-${(short ? MONTHS_SHORT : MONTHS)[x.getMonth()]}`;
  if (year) s += ` ${x.getFullYear()}`;
  if (weekday) s = `${WEEKDAYS[x.getDay()][0].toUpperCase()}${WEEKDAYS[x.getDay()].slice(1)}, ${s}`;
  return s;
};
export const fmtDayLabel = (t) => {
  const x = d(t), today = new Date(), y = new Date();
  y.setDate(today.getDate() - 1);
  if (x.toDateString() === today.toDateString()) return 'Bugun';
  if (x.toDateString() === y.toDateString()) return 'Kecha';
  return fmtDate(x, { year: x.getFullYear() !== today.getFullYear() });
};
export const fmtShortDay = (t) => { const x = d(t); return `${x.getDate()}.${pad(x.getMonth() + 1)}`; };
/** 650000 -> "650 000" */
export const fmtNum = (n) => String(Math.round(n ?? 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
export const fmtSum = (n) => `${fmtNum(n)} so'm`;
/** 1 250 000 -> "1,3 mln", 35 400 -> "35,4 ming" */
export const compact = (n) => {
  if (n == null) return '—';
  const f = (v) => (Math.round(v * 10) / 10).toString().replace('.', ',');
  if (n >= 1e9) return `${f(n / 1e9)} mlrd`;
  if (n >= 1e6) return `${f(n / 1e6)} mln`;
  if (n >= 1e3) return `${f(n / 1e3)} ming`;
  return String(n);
};
