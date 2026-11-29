// Bitta buyruq bilan: chat serveri (8787) + Vite dev server (5173)
import './check-node.mjs';
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';

if (!existsSync('public/models/face_landmarker.task') || !existsSync('public/wasm')) {
  console.error('\n❌ AI modellar topilmadi. Avval shu buyruqni ishga tushiring:  npm run setup\n');
  process.exit(1);
}

// .env ixtiyoriy. Eslatma: "--watch" bilan "--env-file-if-exists" birga ishlatilsa,
// fayl yo'q bo'lganda Node yiqiladi — shuning uchun bayroqni faqat fayl bor bo'lsa qo'shamiz.
const serverArgs = ['--disable-warning=ExperimentalWarning', '--watch'];
if (existsSync('.env')) serverArgs.push('--env-file=.env');
serverArgs.push('server/index.js');

const win = process.platform === 'win32';
const procs = [];
let stopping = false;
const stop = (code = 0) => {
  if (stopping) return;
  stopping = true;
  for (const p of procs) if (p.exitCode === null) p.kill();
  process.exit(code);
};
// shell faqat Windows'dagi npx.cmd uchun kerak; node yo'lida bo'sh joy bo'lishi mumkin ("Program Files")
const run = (cmd, args, shell = false) => {
  const p = spawn(cmd, args, { stdio: 'inherit', shell });
  // Bittasi yiqilsa — ikkinchisini ham to'xtatamiz (yarim ishlaydigan holat qolmasin)
  p.on('exit', (code) => { if (!stopping) { console.error(`\n⚠️  ${cmd} to'xtadi (kod ${code}).`); stop(code ?? 1); } });
  procs.push(p);
};

run(process.execPath, serverArgs);
run(win ? 'npx.cmd' : 'npx', ['vite', '--host'], win);

process.on('SIGINT', () => stop(0));
process.on('SIGTERM', () => stop(0));
