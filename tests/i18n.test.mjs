// Tarjima to'liqligi: har bir kalit ikkala tilda bor, HTML va JS'dagi barcha kalitlar lug'atda mavjud.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { DICT, NAMES_RU, setLang, t, getLang } from '../src/i18n.js';
import { HAIR, LIPS, BROWS } from '../src/palette.js';
import { SHELLAC, NAIL_DESIGNS, NAIL_SHAPES, HENNA_STYLES, HENNA_COLORS } from '../src/handart.js';
import { BROW_SHAPES, BROW_TECHS } from '../src/masks.js';
import { fmtDate, fmtSum, compact, fmtDayLabel } from '../src/format.js';
import { tr, RU_KEYS } from '../server/i18n.js';

const CYR = /[Ѐ-ӿ]/;

test('lug\'at: har bir kalitda o\'zbekcha va ruscha matn bor', () => {
  for (const [k, pair] of Object.entries(DICT)) {
    assert.ok(Array.isArray(pair) && pair.length === 2, `${k}: [uz, ru] bo'lishi kerak`);
    assert.ok(pair[0].trim() && pair[1].trim(), `${k}: bo'sh tarjima`);
    // Ruscha matn kirillda bo'lishi kerak (brend nomlari va kodlar bundan mustasno)
    if (/[a-z]{4,}/i.test(pair[0]) && !/^(MIRRA|API|Payme|Click)/.test(pair[1])) {
      assert.ok(CYR.test(pair[1]), `${k}: ruscha matn kirillda emas — "${pair[1]}"`);
    }
  }
});

test('HTML: barcha data-i18n kalitlari lug\'atda bor', () => {
  for (const f of ['index.html', 'admin.html', 'privacy.html']) {
    const html = readFileSync(f, 'utf8');
    for (const m of html.matchAll(/data-i18n(?:-html|-ph|-title|-aria|-alt)?="([^"]+)"/g)) {
      assert.ok(DICT[m[1]], `${f}: "${m[1]}" kaliti lug'atda yo'q`);
    }
    const key = html.match(/data-title-key="([^"]+)"/)?.[1];
    if (key) assert.ok(DICT[key], `${f}: sarlavha kaliti "${key}" yo'q`);
  }
});

test('JS: barcha t(\'...\') chaqiruvlaridagi kalitlar lug\'atda bor', () => {
  const missing = [];
  for (const f of readdirSync('src').filter((x) => x.endsWith('.js') && x !== 'i18n.js')) {
    const src = readFileSync(`src/${f}`, 'utf8');
    for (const m of src.matchAll(/\bt\(\s*'([a-zA-Z0-9_.]+)'/g)) if (!DICT[m[1]]) missing.push(`${f}: ${m[1]}`);
  }
  assert.deepEqual(missing, []);
});

test('rang va dizayn nomlarining hammasi ruschaga tarjima qilingan', () => {
  const names = [...HAIR, ...LIPS, ...BROWS, ...SHELLAC, ...HENNA_COLORS].flatMap((x) => [x.name, x.level].filter(Boolean))
    .filter((n) => !/^[\d.]+$/.test(n))
    .concat(Object.values(NAIL_DESIGNS), Object.values(NAIL_SHAPES).map((s) => s.label), Object.values(HENNA_STYLES),
      Object.values(BROW_SHAPES), Object.values(BROW_TECHS));
  const missing = names.filter((n) => !NAMES_RU[n]);
  assert.deepEqual(missing, []);
});

test('format: ruscha sanalar, pul va qisqa sonlar', () => {
  setLang('ru');
  try {
    assert.equal(getLang(), 'ru');
    const d = new Date(2026, 10, 29, 9, 5);
    assert.equal(fmtDate(d), '29 ноября');
    assert.equal(fmtDate(d, { weekday: true }), 'Воскресенье, 29 ноября');
    assert.equal(fmtSum(650000), '650 000 сум');
    assert.equal(compact(1_250_000), '1,3 млн');
    assert.equal(compact(35_400), '35,4 тыс.');
    assert.equal(fmtDayLabel(new Date()), 'Сегодня');
    assert.equal(t('look.applied', { name: 'X' }), 'Образ «X» применён');
  } finally { setLang('uz'); }
  assert.equal(fmtDate(new Date(2026, 10, 29)), '29-noyabr');
});

test('server: barcha xato matnlari tarjima qilinadi, dinamik matnlar ham', () => {
  for (const k of RU_KEYS) assert.ok(CYR.test(tr(k, 'ru')), k);
  assert.equal(tr("Kod noto'g'ri. Yana 3 ta urinish qoldi.", 'ru'), 'Неверный код. Осталось попыток: 3.');
  assert.equal(tr('Usta topilmadi', 'uz'), 'Usta topilmadi', 'o\'zbekcha so\'rovda o\'zgarmaydi');
  // index.js dagi barcha o'zbekcha xato matnlari tarjima lug'atida bo'lishi kerak
  const src = readFileSync('server/index.js', 'utf8') + readFileSync('server/db.js', 'utf8');
  const errs = [...src.matchAll(/error: '((?:[^'\\]|\\.)+)'/g), ...src.matchAll(/new Error\('((?:[^'\\]|\\.)+)'\)/g), ...src.matchAll(/const (?:CONSENT_REQUIRED|MASTER_NOT_FOUND) = '((?:[^'\\]|\\.)+)'/g), ...src.matchAll(/const (?:GENERIC_ERROR|BOOKING_[A-Z_]+) = (?:"([^"]+)"|'((?:[^'\\]|\\.)+)')/g)]
    .map((m) => (m[1] ?? m[2]).replace(/\\'/g, "'"))
    .filter((e) => /\s/.test(e) && !/^[a-z_]+$/.test(e));
  const untranslated = errs.filter((e) => !CYR.test(tr(e, 'ru')));
  assert.deepEqual(untranslated, []);
});

test('rang kutubxonasi katta va takrorlanmaydi', () => {
  assert.ok(HAIR.length >= 60 && LIPS.length >= 45 && SHELLAC.length >= 40 && BROWS.length >= 15);
  for (const list of [HAIR, LIPS, BROWS, SHELLAC, HENNA_COLORS]) {
    const names = list.map((x) => x.name);
    assert.equal(new Set(names).size, names.length, 'takror nom');
    for (const x of list) assert.match(x.hex, /^#[0-9a-f]{6}$/i, x.name);
  }
  for (const k of [...new Set([...HAIR, ...LIPS, ...SHELLAC].map((x) => x.fam))]) assert.ok(DICT[`fam.${k}`], k);
});
