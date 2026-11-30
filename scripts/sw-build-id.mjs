// Build'dan keyin: service worker'dagi __BUILD__ ni noyob qiymatga almashtiramiz,
// shunda har yangi versiyada eski sayt fayllari keshi avtomatik tozalanadi (AI modellar keshi saqlanadi).
import { readFileSync, writeFileSync, existsSync } from 'node:fs';

const f = 'dist/sw.js';
if (!existsSync(f)) { console.error('dist/sw.js topilmadi — avval vite build'); process.exit(1); }
const id = Date.now().toString(36);
const src = readFileSync(f, 'utf8');
if (!src.includes("'mirra-assets-__BUILD__'")) { console.error('sw.js da kesh nomi topilmadi'); process.exit(1); }
writeFileSync(f, src.replace("'mirra-assets-__BUILD__'", `'mirra-assets-${id}'`));
console.log(`✓ service worker build: ${id}`);
