// Build'dan keyin service worker'ni to'ldiramiz:
//  * __BUILD__ — noyob kesh nomi: har yangi versiyada eski sayt fayllari keshi tozalanadi (AI modellar keshi saqlanadi);
//  * __PRECACHE__ — sayt qobig'i ro'yxati (oflayn ochilishi uchun o'rnatishda yuklanadi);
//  * __MODELS__ — AI modellar va WebAssembly (fonda yuklanadi).
import { readFileSync, writeFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';

const DIST = 'dist';
const f = join(DIST, 'sw.js');
if (!existsSync(f)) { console.error('dist/sw.js topilmadi — avval vite build'); process.exit(1); }

const walk = (dir) => readdirSync(dir).flatMap((n) => {
  const p = join(dir, n);
  return statSync(p).isDirectory() ? walk(p) : [p];
});
const urls = walk(DIST).map((p) => '/' + relative(DIST, p).split(sep).join('/'));
const isModel = (u) => /^\/(models|wasm)\//.test(u);
// nosimd varianti faqat juda eski brauzerlarga kerak — oldindan yuklamaymiz
const models = urls.filter((u) => isModel(u) && !u.includes('nosimd'));
const shell = ['/', ...urls.filter((u) => !isModel(u) && u !== '/sw.js' && !u.endsWith('.map') && u !== '/index.html')];

let src = readFileSync(f, 'utf8');
for (const marker of ["'mirra-assets-__BUILD__'", '[/*__PRECACHE__*/]', '[/*__MODELS__*/]']) {
  if (!src.includes(marker)) { console.error(`sw.js da ${marker} topilmadi`); process.exit(1); }
}
const id = Date.now().toString(36);
src = src
  .replace("'mirra-assets-__BUILD__'", `'mirra-assets-${id}'`)
  .replace('[/*__PRECACHE__*/]', JSON.stringify(shell))
  .replace('[/*__MODELS__*/]', JSON.stringify(models));
writeFileSync(f, src);
console.log(`✓ service worker build: ${id} · qobiq ${shell.length} fayl · modellar ${models.length}`);
