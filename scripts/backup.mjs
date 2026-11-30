// SQLite bazasining izchil zaxira nusxasi (ishlab turgan serverda ham xavfsiz: VACUUM INTO).
// Foydalanish: node scripts/backup.mjs   (DB_PATH, BACKUP_DIR, BACKUP_KEEP muhit o'zgaruvchilari)
import './check-node.mjs';
import { DatabaseSync } from 'node:sqlite';
import { mkdirSync, readdirSync, rmSync, existsSync } from 'node:fs';
import path from 'node:path';

const DB = process.env.DB_PATH || 'server/mirra.db';
const DIR = process.env.BACKUP_DIR || 'backups';
const KEEP = Number(process.env.BACKUP_KEEP) || 14;

if (!existsSync(DB)) { console.error(`❌ Baza topilmadi: ${DB}`); process.exit(1); }
mkdirSync(DIR, { recursive: true });
const stamp = new Date().toISOString().replace(/[:T]/g, '-').slice(0, 19);
const out = path.join(DIR, `mirra-${stamp}.db`);
const db = new DatabaseSync(DB);
db.exec(`VACUUM INTO '${out.replace(/'/g, "''")}'`);
db.close();
const old = readdirSync(DIR).filter((f) => /^mirra-.*\.db$/.test(f)).sort().reverse().slice(KEEP);
old.forEach((f) => rmSync(path.join(DIR, f)));
console.log(`✓ Zaxira: ${out}${old.length ? ` (eski ${old.length} ta o'chirildi)` : ''}`);
