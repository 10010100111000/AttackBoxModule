import {
  createHmac,
  randomBytes,
  scrypt as scryptCallback,
  timingSafeEqual,
} from 'node:crypto';
import { promisify } from 'node:util';
import { db } from './db.js';

const scrypt = promisify(scryptCallback);

const KEY_BYTES = 64;
const WINDOW_SECONDS = 15 * 60;
const MAX_FAILURES = 5;
const LOCK_SECONDS = 15 * 60;
const RATE_LIMIT_PEPPER = process.env.RATE_LIMIT_PEPPER || 'development-only-change-this-pepper';
if (process.env.NODE_ENV === 'production' && (!process.env.RATE_LIMIT_PEPPER || process.env.RATE_LIMIT_PEPPER.length < 32)) {
  throw new Error('RATE_LIMIT_PEPPER must be set in production');
}

export async function hashPassword(password) {
  const salt = randomBytes(16);
  const derived = await scrypt(password, salt, KEY_BYTES);
  return 'scrypt

export const DUMMY_PASSWORD_HASH = hashPassword(randomBytes(32).toString('hex'));

export async function verifyPassword(password, encoded) {
  if (typeof password !== 'string' || typeof encoded !== 'string') return false;
  const [scheme, saltText, hashText] = encoded.split('$');
  if (scheme !== 'scrypt' || !saltText || !hashText) return false;

  try {
    const salt = Buffer.from(saltText, 'base64url');
    const expected = Buffer.from(hashText, 'base64url');
    if (expected.length !== KEY_BYTES || salt.length !== 16) return false;
    const actual = await scrypt(password, salt, KEY_BYTES);
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

function attemptKey(username, ipAddress) {
  const normalized = String(username || '').trim().toLowerCase().slice(0, 128);
  const ip = String(ipAddress || 'unknown').slice(0, 128);
  return createHmac('sha256', RATE_LIMIT_PEPPER)
    .update(normalized)
    .update('\0')
    .update(ip)
    .digest('hex');
}

export function isLoginRateLimited(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const row = db.prepare('SELECT locked_until FROM login_attempts WHERE attempt_key = ?').get(key);
  return Boolean(row?.locked_until && row.locked_until > Math.floor(Date.now() / 1000));
}

export function recordLoginFailure(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const timestamp = Math.floor(Date.now() / 1000);
  const current = db.prepare('SELECT failed_count, window_started_at FROM login_attempts WHERE attempt_key = ?').get(key);

  if (!current || timestamp - current.window_started_at >= WINDOW_SECONDS) {
    db.prepare(`
      INSERT INTO login_attempts(attempt_key, failed_count, window_started_at, locked_until, updated_at)
      VALUES (?, 1, ?, NULL, ?)
      ON CONFLICT(attempt_key) DO UPDATE SET
        failed_count = 1,
        window_started_at = excluded.window_started_at,
        locked_until = NULL,
        updated_at = excluded.updated_at
    `).run(key, timestamp, timestamp);
    return;
  }

  const failures = current.failed_count + 1;
  const lockedUntil = failures >= MAX_FAILURES ? timestamp + LOCK_SECONDS : null;
  db.prepare(`
    UPDATE login_attempts
    SET failed_count = ?, locked_until = ?, updated_at = ?
    WHERE attempt_key = ?
  `).run(failures, lockedUntil, timestamp, key);
}

export function clearLoginFailures(username, ipAddress) {
  db.prepare('DELETE FROM login_attempts WHERE attempt_key = ?')
    .run(attemptKey(username, ipAddress));
}
 + salt.toString('base64url') + '
}

export const DUMMY_PASSWORD_HASH = hashPassword(randomBytes(32).toString('hex'));

export async function verifyPassword(password, encoded) {
  if (typeof password !== 'string' || typeof encoded !== 'string') return false;
  const [scheme, saltText, hashText] = encoded.split('$');
  if (scheme !== 'scrypt' || !saltText || !hashText) return false;

  try {
    const salt = Buffer.from(saltText, 'base64url');
    const expected = Buffer.from(hashText, 'base64url');
    if (expected.length !== KEY_BYTES || salt.length !== 16) return false;
    const actual = await scrypt(password, salt, KEY_BYTES);
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

function attemptKey(username, ipAddress) {
  const normalized = String(username || '').trim().toLowerCase().slice(0, 128);
  const ip = String(ipAddress || 'unknown').slice(0, 128);
  return createHmac('sha256', RATE_LIMIT_PEPPER)
    .update(normalized)
    .update('\0')
    .update(ip)
    .digest('hex');
}

export function isLoginRateLimited(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const row = db.prepare('SELECT locked_until FROM login_attempts WHERE attempt_key = ?').get(key);
  return Boolean(row?.locked_until && row.locked_until > Math.floor(Date.now() / 1000));
}

export function recordLoginFailure(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const timestamp = Math.floor(Date.now() / 1000);
  const current = db.prepare('SELECT failed_count, window_started_at FROM login_attempts WHERE attempt_key = ?').get(key);

  if (!current || timestamp - current.window_started_at >= WINDOW_SECONDS) {
    db.prepare(`
      INSERT INTO login_attempts(attempt_key, failed_count, window_started_at, locked_until, updated_at)
      VALUES (?, 1, ?, NULL, ?)
      ON CONFLICT(attempt_key) DO UPDATE SET
        failed_count = 1,
        window_started_at = excluded.window_started_at,
        locked_until = NULL,
        updated_at = excluded.updated_at
    `).run(key, timestamp, timestamp);
    return;
  }

  const failures = current.failed_count + 1;
  const lockedUntil = failures >= MAX_FAILURES ? timestamp + LOCK_SECONDS : null;
  db.prepare(`
    UPDATE login_attempts
    SET failed_count = ?, locked_until = ?, updated_at = ?
    WHERE attempt_key = ?
  `).run(failures, lockedUntil, timestamp, key);
}

export function clearLoginFailures(username, ipAddress) {
  db.prepare('DELETE FROM login_attempts WHERE attempt_key = ?')
    .run(attemptKey(username, ipAddress));
}
 + derived.toString('base64url');
}

export const DUMMY_PASSWORD_HASH = hashPassword(randomBytes(32).toString('hex'));

export async function verifyPassword(password, encoded) {
  if (typeof password !== 'string' || typeof encoded !== 'string') return false;
  const [scheme, saltText, hashText] = encoded.split('$');
  if (scheme !== 'scrypt' || !saltText || !hashText) return false;

  try {
    const salt = Buffer.from(saltText, 'base64url');
    const expected = Buffer.from(hashText, 'base64url');
    if (expected.length !== KEY_BYTES || salt.length !== 16) return false;
    const actual = await scrypt(password, salt, KEY_BYTES);
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

function attemptKey(username, ipAddress) {
  const normalized = String(username || '').trim().toLowerCase().slice(0, 128);
  const ip = String(ipAddress || 'unknown').slice(0, 128);
  return createHmac('sha256', RATE_LIMIT_PEPPER)
    .update(normalized)
    .update('\0')
    .update(ip)
    .digest('hex');
}

export function isLoginRateLimited(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const row = db.prepare('SELECT locked_until FROM login_attempts WHERE attempt_key = ?').get(key);
  return Boolean(row?.locked_until && row.locked_until > Math.floor(Date.now() / 1000));
}

export function recordLoginFailure(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const timestamp = Math.floor(Date.now() / 1000);
  const current = db.prepare('SELECT failed_count, window_started_at FROM login_attempts WHERE attempt_key = ?').get(key);

  if (!current || timestamp - current.window_started_at >= WINDOW_SECONDS) {
    db.prepare(`
      INSERT INTO login_attempts(attempt_key, failed_count, window_started_at, locked_until, updated_at)
      VALUES (?, 1, ?, NULL, ?)
      ON CONFLICT(attempt_key) DO UPDATE SET
        failed_count = 1,
        window_started_at = excluded.window_started_at,
        locked_until = NULL,
        updated_at = excluded.updated_at
    `).run(key, timestamp, timestamp);
    return;
  }

  const failures = current.failed_count + 1;
  const lockedUntil = failures >= MAX_FAILURES ? timestamp + LOCK_SECONDS : null;
  db.prepare(`
    UPDATE login_attempts
    SET failed_count = ?, locked_until = ?, updated_at = ?
    WHERE attempt_key = ?
  `).run(failures, lockedUntil, timestamp, key);
}

export function clearLoginFailures(username, ipAddress) {
  db.prepare('DELETE FROM login_attempts WHERE attempt_key = ?')
    .run(attemptKey(username, ipAddress));
}
 + salt.toString('base64url') + '

export const DUMMY_PASSWORD_HASH = hashPassword(randomBytes(32).toString('hex'));

export async function verifyPassword(password, encoded) {
  if (typeof password !== 'string' || typeof encoded !== 'string') return false;
  const [scheme, saltText, hashText] = encoded.split('$');
  if (scheme !== 'scrypt' || !saltText || !hashText) return false;

  try {
    const salt = Buffer.from(saltText, 'base64url');
    const expected = Buffer.from(hashText, 'base64url');
    if (expected.length !== KEY_BYTES || salt.length !== 16) return false;
    const actual = await scrypt(password, salt, KEY_BYTES);
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

function attemptKey(username, ipAddress) {
  const normalized = String(username || '').trim().toLowerCase().slice(0, 128);
  const ip = String(ipAddress || 'unknown').slice(0, 128);
  return createHmac('sha256', RATE_LIMIT_PEPPER)
    .update(normalized)
    .update('\0')
    .update(ip)
    .digest('hex');
}

export function isLoginRateLimited(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const row = db.prepare('SELECT locked_until FROM login_attempts WHERE attempt_key = ?').get(key);
  return Boolean(row?.locked_until && row.locked_until > Math.floor(Date.now() / 1000));
}

export function recordLoginFailure(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const timestamp = Math.floor(Date.now() / 1000);
  const current = db.prepare('SELECT failed_count, window_started_at FROM login_attempts WHERE attempt_key = ?').get(key);

  if (!current || timestamp - current.window_started_at >= WINDOW_SECONDS) {
    db.prepare(`
      INSERT INTO login_attempts(attempt_key, failed_count, window_started_at, locked_until, updated_at)
      VALUES (?, 1, ?, NULL, ?)
      ON CONFLICT(attempt_key) DO UPDATE SET
        failed_count = 1,
        window_started_at = excluded.window_started_at,
        locked_until = NULL,
        updated_at = excluded.updated_at
    `).run(key, timestamp, timestamp);
    return;
  }

  const failures = current.failed_count + 1;
  const lockedUntil = failures >= MAX_FAILURES ? timestamp + LOCK_SECONDS : null;
  db.prepare(`
    UPDATE login_attempts
    SET failed_count = ?, locked_until = ?, updated_at = ?
    WHERE attempt_key = ?
  `).run(failures, lockedUntil, timestamp, key);
}

export function clearLoginFailures(username, ipAddress) {
  db.prepare('DELETE FROM login_attempts WHERE attempt_key = ?')
    .run(attemptKey(username, ipAddress));
}
 + salt.toString('base64url') + '
}

export const DUMMY_PASSWORD_HASH = hashPassword(randomBytes(32).toString('hex'));

export async function verifyPassword(password, encoded) {
  if (typeof password !== 'string' || typeof encoded !== 'string') return false;
  const [scheme, saltText, hashText] = encoded.split('$');
  if (scheme !== 'scrypt' || !saltText || !hashText) return false;

  try {
    const salt = Buffer.from(saltText, 'base64url');
    const expected = Buffer.from(hashText, 'base64url');
    if (expected.length !== KEY_BYTES || salt.length !== 16) return false;
    const actual = await scrypt(password, salt, KEY_BYTES);
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

function attemptKey(username, ipAddress) {
  const normalized = String(username || '').trim().toLowerCase().slice(0, 128);
  const ip = String(ipAddress || 'unknown').slice(0, 128);
  return createHmac('sha256', RATE_LIMIT_PEPPER)
    .update(normalized)
    .update('\0')
    .update(ip)
    .digest('hex');
}

export function isLoginRateLimited(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const row = db.prepare('SELECT locked_until FROM login_attempts WHERE attempt_key = ?').get(key);
  return Boolean(row?.locked_until && row.locked_until > Math.floor(Date.now() / 1000));
}

export function recordLoginFailure(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const timestamp = Math.floor(Date.now() / 1000);
  const current = db.prepare('SELECT failed_count, window_started_at FROM login_attempts WHERE attempt_key = ?').get(key);

  if (!current || timestamp - current.window_started_at >= WINDOW_SECONDS) {
    db.prepare(`
      INSERT INTO login_attempts(attempt_key, failed_count, window_started_at, locked_until, updated_at)
      VALUES (?, 1, ?, NULL, ?)
      ON CONFLICT(attempt_key) DO UPDATE SET
        failed_count = 1,
        window_started_at = excluded.window_started_at,
        locked_until = NULL,
        updated_at = excluded.updated_at
    `).run(key, timestamp, timestamp);
    return;
  }

  const failures = current.failed_count + 1;
  const lockedUntil = failures >= MAX_FAILURES ? timestamp + LOCK_SECONDS : null;
  db.prepare(`
    UPDATE login_attempts
    SET failed_count = ?, locked_until = ?, updated_at = ?
    WHERE attempt_key = ?
  `).run(failures, lockedUntil, timestamp, key);
}

export function clearLoginFailures(username, ipAddress) {
  db.prepare('DELETE FROM login_attempts WHERE attempt_key = ?')
    .run(attemptKey(username, ipAddress));
}
 + derived.toString('base64url');
}

export const DUMMY_PASSWORD_HASH = hashPassword(randomBytes(32).toString('hex'));

export async function verifyPassword(password, encoded) {
  if (typeof password !== 'string' || typeof encoded !== 'string') return false;
  const [scheme, saltText, hashText] = encoded.split('$');
  if (scheme !== 'scrypt' || !saltText || !hashText) return false;

  try {
    const salt = Buffer.from(saltText, 'base64url');
    const expected = Buffer.from(hashText, 'base64url');
    if (expected.length !== KEY_BYTES || salt.length !== 16) return false;
    const actual = await scrypt(password, salt, KEY_BYTES);
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

function attemptKey(username, ipAddress) {
  const normalized = String(username || '').trim().toLowerCase().slice(0, 128);
  const ip = String(ipAddress || 'unknown').slice(0, 128);
  return createHmac('sha256', RATE_LIMIT_PEPPER)
    .update(normalized)
    .update('\0')
    .update(ip)
    .digest('hex');
}

export function isLoginRateLimited(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const row = db.prepare('SELECT locked_until FROM login_attempts WHERE attempt_key = ?').get(key);
  return Boolean(row?.locked_until && row.locked_until > Math.floor(Date.now() / 1000));
}

export function recordLoginFailure(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const timestamp = Math.floor(Date.now() / 1000);
  const current = db.prepare('SELECT failed_count, window_started_at FROM login_attempts WHERE attempt_key = ?').get(key);

  if (!current || timestamp - current.window_started_at >= WINDOW_SECONDS) {
    db.prepare(`
      INSERT INTO login_attempts(attempt_key, failed_count, window_started_at, locked_until, updated_at)
      VALUES (?, 1, ?, NULL, ?)
      ON CONFLICT(attempt_key) DO UPDATE SET
        failed_count = 1,
        window_started_at = excluded.window_started_at,
        locked_until = NULL,
        updated_at = excluded.updated_at
    `).run(key, timestamp, timestamp);
    return;
  }

  const failures = current.failed_count + 1;
  const lockedUntil = failures >= MAX_FAILURES ? timestamp + LOCK_SECONDS : null;
  db.prepare(`
    UPDATE login_attempts
    SET failed_count = ?, locked_until = ?, updated_at = ?
    WHERE attempt_key = ?
  `).run(failures, lockedUntil, timestamp, key);
}

export function clearLoginFailures(username, ipAddress) {
  db.prepare('DELETE FROM login_attempts WHERE attempt_key = ?')
    .run(attemptKey(username, ipAddress));
}
 + derived.toString('base64url');
}

export const DUMMY_PASSWORD_HASH = hashPassword(randomBytes(32).toString('hex'));

export async function verifyPassword(password, encoded) {
  if (typeof password !== 'string' || typeof encoded !== 'string') return false;
  const [scheme, saltText, hashText] = encoded.split('$');
  if (scheme !== 'scrypt' || !saltText || !hashText) return false;

  try {
    const salt = Buffer.from(saltText, 'base64url');
    const expected = Buffer.from(hashText, 'base64url');
    if (expected.length !== KEY_BYTES || salt.length !== 16) return false;
    const actual = await scrypt(password, salt, KEY_BYTES);
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

function attemptKey(username, ipAddress) {
  const normalized = String(username || '').trim().toLowerCase().slice(0, 128);
  const ip = String(ipAddress || 'unknown').slice(0, 128);
  return createHmac('sha256', RATE_LIMIT_PEPPER)
    .update(normalized)
    .update('\0')
    .update(ip)
    .digest('hex');
}

export function isLoginRateLimited(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const row = db.prepare('SELECT locked_until FROM login_attempts WHERE attempt_key = ?').get(key);
  return Boolean(row?.locked_until && row.locked_until > Math.floor(Date.now() / 1000));
}

export function recordLoginFailure(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const timestamp = Math.floor(Date.now() / 1000);
  const current = db.prepare('SELECT failed_count, window_started_at FROM login_attempts WHERE attempt_key = ?').get(key);

  if (!current || timestamp - current.window_started_at >= WINDOW_SECONDS) {
    db.prepare(`
      INSERT INTO login_attempts(attempt_key, failed_count, window_started_at, locked_until, updated_at)
      VALUES (?, 1, ?, NULL, ?)
      ON CONFLICT(attempt_key) DO UPDATE SET
        failed_count = 1,
        window_started_at = excluded.window_started_at,
        locked_until = NULL,
        updated_at = excluded.updated_at
    `).run(key, timestamp, timestamp);
    return;
  }

  const failures = current.failed_count + 1;
  const lockedUntil = failures >= MAX_FAILURES ? timestamp + LOCK_SECONDS : null;
  db.prepare(`
    UPDATE login_attempts
    SET failed_count = ?, locked_until = ?, updated_at = ?
    WHERE attempt_key = ?
  `).run(failures, lockedUntil, timestamp, key);
}

export function clearLoginFailures(username, ipAddress) {
  db.prepare('DELETE FROM login_attempts WHERE attempt_key = ?')
    .run(attemptKey(username, ipAddress));
}
 + salt.toString('base64url') + '
}

export const DUMMY_PASSWORD_HASH = hashPassword(randomBytes(32).toString('hex'));

export async function verifyPassword(password, encoded) {
  if (typeof password !== 'string' || typeof encoded !== 'string') return false;
  const [scheme, saltText, hashText] = encoded.split('$');
  if (scheme !== 'scrypt' || !saltText || !hashText) return false;

  try {
    const salt = Buffer.from(saltText, 'base64url');
    const expected = Buffer.from(hashText, 'base64url');
    if (expected.length !== KEY_BYTES || salt.length !== 16) return false;
    const actual = await scrypt(password, salt, KEY_BYTES);
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

function attemptKey(username, ipAddress) {
  const normalized = String(username || '').trim().toLowerCase().slice(0, 128);
  const ip = String(ipAddress || 'unknown').slice(0, 128);
  return createHmac('sha256', RATE_LIMIT_PEPPER)
    .update(normalized)
    .update('\0')
    .update(ip)
    .digest('hex');
}

export function isLoginRateLimited(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const row = db.prepare('SELECT locked_until FROM login_attempts WHERE attempt_key = ?').get(key);
  return Boolean(row?.locked_until && row.locked_until > Math.floor(Date.now() / 1000));
}

export function recordLoginFailure(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const timestamp = Math.floor(Date.now() / 1000);
  const current = db.prepare('SELECT failed_count, window_started_at FROM login_attempts WHERE attempt_key = ?').get(key);

  if (!current || timestamp - current.window_started_at >= WINDOW_SECONDS) {
    db.prepare(`
      INSERT INTO login_attempts(attempt_key, failed_count, window_started_at, locked_until, updated_at)
      VALUES (?, 1, ?, NULL, ?)
      ON CONFLICT(attempt_key) DO UPDATE SET
        failed_count = 1,
        window_started_at = excluded.window_started_at,
        locked_until = NULL,
        updated_at = excluded.updated_at
    `).run(key, timestamp, timestamp);
    return;
  }

  const failures = current.failed_count + 1;
  const lockedUntil = failures >= MAX_FAILURES ? timestamp + LOCK_SECONDS : null;
  db.prepare(`
    UPDATE login_attempts
    SET failed_count = ?, locked_until = ?, updated_at = ?
    WHERE attempt_key = ?
  `).run(failures, lockedUntil, timestamp, key);
}

export function clearLoginFailures(username, ipAddress) {
  db.prepare('DELETE FROM login_attempts WHERE attempt_key = ?')
    .run(attemptKey(username, ipAddress));
}
 + derived.toString('base64url');
}

export const DUMMY_PASSWORD_HASH = hashPassword(randomBytes(32).toString('hex'));

export async function verifyPassword(password, encoded) {
  if (typeof password !== 'string' || typeof encoded !== 'string') return false;
  const [scheme, saltText, hashText] = encoded.split('$');
  if (scheme !== 'scrypt' || !saltText || !hashText) return false;

  try {
    const salt = Buffer.from(saltText, 'base64url');
    const expected = Buffer.from(hashText, 'base64url');
    if (expected.length !== KEY_BYTES || salt.length !== 16) return false;
    const actual = await scrypt(password, salt, KEY_BYTES);
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

function attemptKey(username, ipAddress) {
  const normalized = String(username || '').trim().toLowerCase().slice(0, 128);
  const ip = String(ipAddress || 'unknown').slice(0, 128);
  return createHmac('sha256', RATE_LIMIT_PEPPER)
    .update(normalized)
    .update('\0')
    .update(ip)
    .digest('hex');
}

export function isLoginRateLimited(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const row = db.prepare('SELECT locked_until FROM login_attempts WHERE attempt_key = ?').get(key);
  return Boolean(row?.locked_until && row.locked_until > Math.floor(Date.now() / 1000));
}

export function recordLoginFailure(username, ipAddress) {
  const key = attemptKey(username, ipAddress);
  const timestamp = Math.floor(Date.now() / 1000);
  const current = db.prepare('SELECT failed_count, window_started_at FROM login_attempts WHERE attempt_key = ?').get(key);

  if (!current || timestamp - current.window_started_at >= WINDOW_SECONDS) {
    db.prepare(`
      INSERT INTO login_attempts(attempt_key, failed_count, window_started_at, locked_until, updated_at)
      VALUES (?, 1, ?, NULL, ?)
      ON CONFLICT(attempt_key) DO UPDATE SET
        failed_count = 1,
        window_started_at = excluded.window_started_at,
        locked_until = NULL,
        updated_at = excluded.updated_at
    `).run(key, timestamp, timestamp);
    return;
  }

  const failures = current.failed_count + 1;
  const lockedUntil = failures >= MAX_FAILURES ? timestamp + LOCK_SECONDS : null;
  db.prepare(`
    UPDATE login_attempts
    SET failed_count = ?, locked_until = ?, updated_at = ?
    WHERE attempt_key = ?
  `).run(failures, lockedUntil, timestamp, key);
}

export function clearLoginFailures(username, ipAddress) {
  db.prepare('DELETE FROM login_attempts WHERE attempt_key = ?')
    .run(attemptKey(username, ipAddress));
}
