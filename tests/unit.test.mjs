// Sof funksiyalar uchun unit testlar (brauzer va server talab qilmaydi)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { fmtNum, fmtSum, compact, fmtDate, fmtTime } from '../src/format.js';
import { hex2rgb, rgb2hex, rgb2hsl, hsl2rgb, kmeans, undertone, outfitHarmony, HAIR, LIPS } from '../src/palette.js';
import { parseYoutubeId, usefulness } from '../server/youtube.js';
import { depositAmount, paymentUrl } from '../server/payments.js';
import { HandArt } from '../src/handart.js';
import { readFileSync } from 'node:fs';

const HANDS = JSON.parse(readFileSync(new URL('./fixtures/hands.json', import.meta.url)));
const FINGER_JOINTS = [[8, 6], [12, 10], [16, 14], [20, 18]]; // [uch, o'rta bo'g'im]

test('format: so\'m va katta sonlar', () => {
  assert.equal(fmtNum(650000), '650 000');
  assert.equal(fmtSum(1250000), '1 250 000 so\'m');
  assert.equal(compact(1_250_000), '1,3 mln');
  assert.equal(compact(35_400), '35,4 ming');
  assert.equal(compact(999), '999');
  assert.equal(compact(null), '—');
});

test('format: o\'zbekcha sana va vaqt', () => {
  const d = new Date(2026, 10, 29, 9, 5);
  assert.equal(fmtTime(d), '09:05');
  assert.equal(fmtDate(d), '29-noyabr');
  assert.equal(fmtDate(d, { weekday: true }), 'Yakshanba, 29-noyabr');
  assert.equal(fmtDate(d, { short: true, year: true }), '29-noy 2026');
});

test('palette: hex ↔ rgb ↔ hsl aylanishi yo\'qotishsiz', () => {
  for (const { hex } of [...HAIR, ...LIPS]) {
    assert.equal(rgb2hex(hex2rgb(hex)), hex.toLowerCase());
    const back = rgb2hex(hsl2rgb(rgb2hsl(hex2rgb(hex))));
    assert.equal(back, hex.toLowerCase(), `${hex} hsl orqali`);
  }
});

test('palette: k-means ikki aniq rangni ajratadi', () => {
  const px = [...Array(200).fill([1, 0, 0]), ...Array(100).fill([0, 0, 1])];
  const res = kmeans(px, 3);
  assert.ok(res.length >= 2);
  assert.deepEqual(res[0].rgb.map(Math.round), [1, 0, 0], 'eng ko\'p uchragan rang birinchi');
  assert.ok(Math.abs(res[0].weight - 2 / 3) < 0.01);
});

test('palette: teri ohangi va libos garmoniyasi', () => {
  assert.equal(undertone([0.85, 0.65, 0.45]), 'warm');
  assert.equal(undertone([0.85, 0.72, 0.75]), 'cool');
  const h = outfitHarmony([0.1, 0.2, 0.6]);
  for (const c of [h.lip, h.hair, h.accent]) c.forEach((v) => assert.ok(v >= 0 && v <= 1));
  assert.equal(outfitHarmony([0.5, 0.5, 0.5]).neutral, true);
});

test('youtube: havolalardan ID', () => {
  assert.equal(parseYoutubeId('https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10'), 'dQw4w9WgXcQ');
  assert.equal(parseYoutubeId('https://youtu.be/dQw4w9WgXcQ'), 'dQw4w9WgXcQ');
  assert.equal(parseYoutubeId('https://www.youtube.com/shorts/dQw4w9WgXcQ'), 'dQw4w9WgXcQ');
  assert.equal(parseYoutubeId('dQw4w9WgXcQ'), 'dQw4w9WgXcQ');
  assert.equal(parseYoutubeId('not a link'), null);
});

test('youtube: foydalilik — layk nisbati muhimroq', () => {
  const popular = usefulness({ views: 5_000_000, likes: 20_000 });  // 0,4%
  const useful = usefulness({ views: 800_000, likes: 48_000 });     // 6%
  assert.ok(useful > popular);
  assert.equal(usefulness({ views: 0, likes: 0 }), 0);
});

test('to\'lov: zaklad summasi va Payme havolasi', () => {
  process.env.DEPOSIT_PERCENT = '30';
  assert.equal(depositAmount(650000), 195000);
  assert.equal(depositAmount(333333), 100000); // 100 so'mgacha yaxlitlanadi
  process.env.PAYME_MERCHANT_ID = 'm1';
  const url = paymentUrl('payme', { id: '42', amount: 195000 }, 'https://x.uz/#chat');
  const decoded = Buffer.from(url.split('/').pop(), 'base64').toString();
  assert.equal(decoded, 'm=m1;ac.order_id=42;a=19500000;c=https://x.uz/#chat'); // tiyinda
});

test('tirnoqlar: real qo\'l suratlarida faqat ishonchli holatda chiziladi', () => {
  // Chap qo'lning orqa tomoni, barmoqlar yoyilgan — barcha tirnoqlar chizilishi kerak
  const fl = HANDS.flowers;
  assert.equal(HandArt.backFacing(fl), true, 'flowers: kaftning orqa tomoni');
  assert.equal(FINGER_JOINTS.filter(([t, p]) => HandArt.fingerCurled(fl.landmarks, t, p)).length, 0, 'flowers: barmoqlar yoyilgan');
  // Musht holati: MediaPipe nuqtalari teskari (bosh barmoq pastda) — tirnoq chizilmasligi va maslahat chiqishi kerak
  const fr = HANDS.french;
  assert.equal(HandArt.backFacing(fr), false, 'french: ishonchsiz holat — lak chizilmaydi');
});
