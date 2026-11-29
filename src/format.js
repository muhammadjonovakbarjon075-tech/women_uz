// O'zbekcha va ruscha formatlash. Brauzerlarning ko'pchiligida "uz-UZ" lokali to'liq emas
// (masalan Chromium "M11 29, Sun" qaytaradi), shuning uchun o'zimiz formatlaymiz.
// Til i18n.js dan olinadi; Node (testlar) muhitida ham ishlaydi.
import { getLang } from './i18n.js';

const L = {
  uz: {
    months: ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'],
    short: ['yan', 'fev', 'mar', 'apr', 'may', 'iyn', 'iyl', 'avg', 'sen', 'okt', 'noy', 'dek'],
    weekdays: ['yakshanba', 'dushanba', 'seshanba', 'chorshanba', 'payshanba', 'juma', 'shanba'],
    today: 'Bugun', yesterday: 'Kecha', sum: "so'm", k: 'ming', m: 'mln', b: 'mlrd',
    date: (day, mon) => `${day}-${mon}`,
  },
  ru: {
    months: ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'],
    short: ['янв', 'фев', 'мар', 'апр', 'мая', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек'],
    weekdays: ['воскресенье', 'понедельник', 'вторник', 'среда', 'четверг', 'пятница', 'суббота'],
    today: 'Сегодня', yesterday: 'Вчера', sum: 'сум', k: 'тыс.', m: 'млн', b: 'млрд',
    date: (day, mon) => `${day} ${mon}`,
  },
};
const loc = () => L[getLang()] ?? L.uz;

const pad = (n) => String(n).padStart(2, '0');
const d = (t) => (t instanceof Date ? t : new Date(t));
const cap = (s) => s[0].toUpperCase() + s.slice(1);

export const shortMonth = (i) => loc().short[i];
export const fmtTime = (t) => { const x = d(t); return `${pad(x.getHours())}:${pad(x.getMinutes())}`; };
export const fmtDate = (t, { year = false, weekday = false, short = false } = {}) => {
  const x = d(t), l = loc();
  let s = l.date(x.getDate(), (short ? l.short : l.months)[x.getMonth()]);
  if (year) s += ` ${x.getFullYear()}`;
  if (weekday) s = `${cap(l.weekdays[x.getDay()])}, ${s}`;
  return s;
};
export const fmtDayLabel = (t) => {
  const x = d(t), today = new Date(), y = new Date();
  y.setDate(today.getDate() - 1);
  if (x.toDateString() === today.toDateString()) return loc().today;
  if (x.toDateString() === y.toDateString()) return loc().yesterday;
  return fmtDate(x, { year: x.getFullYear() !== today.getFullYear() });
};
export const fmtShortDay = (t) => { const x = d(t); return `${x.getDate()}.${pad(x.getMonth() + 1)}`; };
/** 650000 -> "650 000" */
export const fmtNum = (n) => String(Math.round(n ?? 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
export const fmtSum = (n) => `${fmtNum(n)} ${loc().sum}`;
/** 1 250 000 -> "1,3 mln" / "1,3 млн", 35 400 -> "35,4 ming" / "35,4 тыс." */
export const compact = (n) => {
  if (n == null) return '—';
  const l = loc();
  const f = (v) => (Math.round(v * 10) / 10).toString().replace('.', ',');
  if (n >= 1e9) return `${f(n / 1e9)} ${l.b}`;
  if (n >= 1e6) return `${f(n / 1e6)} ${l.m}`;
  if (n >= 1e3) return `${f(n / 1e3)} ${l.k}`;
  return String(n);
};
