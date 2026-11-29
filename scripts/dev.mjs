// Bitta buyruq bilan: chat serveri + Vite dev server
import './check-node.mjs';
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';

if (!existsSync('public/models/face_landmarker.task') || !existsSync('public/wasm')) {
  console.error('\n❌ AI modellar topilmadi. Avval shu buyruqni ishga tushiring:  npm run setup\n');
  process.exit(1);
}
const run = (cmd, args) => spawn(cmd, args, { stdio: 'inherit', shell: process.platform === 'win32' });
const procs = [
  run('node', ['--disable-warning=ExperimentalWarning', '--env-file-if-exists=.env', '--watch', 'server/index.js']),
  run('npx', ['vite', '--host']),
];
const stop = () => { procs.forEach((p) => p.kill()); process.exit(); };
process.on('SIGINT', stop);
process.on('SIGTERM', stop);
