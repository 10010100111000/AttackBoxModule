import { spawn } from 'node:child_process';
import { chownSync, chmodSync, existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { randomBytes } from 'node:crypto';

const dataDir = '/data';
const secretFile = process.env.SPEEDNET_JWT_SECRET_FILE || '/data/jwt-secret';
mkdirSync(dataDir, { recursive: true });
chownSync(dataDir, 10001, 10001);

if (!existsSync(secretFile)) {
  writeFileSync(secretFile, randomBytes(32).toString('hex'), { mode: 0o600, flag: 'wx' });
}
chownSync(secretFile, 10001, 10001);
chmodSync(secretFile, 0o400);

const app = spawn(process.execPath, ['server/index.js'], {
  cwd: '/opt/speednet',
  env: process.env,
  uid: 10001,
  gid: 10001,
  stdio: 'inherit'
});
const proxy = spawn('nginx', ['-g', 'daemon off;'], { stdio: 'inherit' });

let stopping = false;
let exitCount = 0;
let exitCode = 0;

function stop(code) {
  if (stopping) return;
  stopping = true;
  exitCode = code ?? 0;
  if (app.exitCode === null) app.kill('SIGTERM');
  if (proxy.exitCode === null) proxy.kill('SIGQUIT');
  setTimeout(() => process.exit(exitCode || 1), 10000).unref();
}

function onChildExit(code) {
  exitCount += 1;
  if (!stopping) stop(code ?? 1);
  if (exitCount >= 2) process.exit(exitCode);
}

app.on('error', () => stop(1));
proxy.on('error', () => stop(1));
app.on('exit', onChildExit);
proxy.on('exit', onChildExit);
process.once('SIGINT', () => stop(0));
process.once('SIGTERM', () => stop(0));
