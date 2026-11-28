// Bitta buyruq bilan: chat serveri + Vite dev server
import { spawn } from 'node:child_process';
const run = (cmd, args) => spawn(cmd, args, { stdio: 'inherit', shell: process.platform === 'win32' });
const procs = [
  run('node', ['--disable-warning=ExperimentalWarning', '--watch', 'server/index.js']),
  run('npx', ['vite', '--host']),
];
const stop = () => { procs.forEach((p) => p.kill()); process.exit(); };
process.on('SIGINT', stop);
process.on('SIGTERM', stop);
