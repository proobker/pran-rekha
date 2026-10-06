import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const npm = process.platform === 'win32' ? 'npm.cmd' : 'npm';

function supervise(name, args) {
  let stopping = false;
  function start() {
    if (stopping) return;
    console.log(`[${name}] Starting: ${npm} ${args.join(' ')}`);
    // stdio: ['ignore', 'inherit', 'inherit'] prevents Next.js from reading EOF on stdin in background tasks
    const proc = spawn(npm, args, { cwd: root, shell: true, stdio: ['ignore', 'inherit', 'inherit'] });
    proc.on('exit', (code, signal) => {
      console.log(`[${name}] Process exited (code: ${code}, signal: ${signal}).`);
      if (!stopping) {
        console.log(`[${name}] Auto-restarting in 1s...`);
        setTimeout(start, 1000);
      }
    });
    proc.on('error', (err) => {
      console.error(`[${name}] Process error:`, err);
    });
  }
  start();
}

console.log('[supervisor] Launching robust dev processes...');
supervise('api', ['run', 'dev', '--workspace', '@pran-rekha/server']);
supervise('web', ['run', 'dev', '--workspace', '@pran-rekha/web']);

// Keep parent event loop alive indefinitely
setInterval(() => {}, 1000 * 60 * 60);

