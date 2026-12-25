import Database from 'better-sqlite3';
import bcrypt from 'bcryptjs';
import { randomBytes } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const DEFAULT_FLAG_FILE = fileURLToPath(new URL('../flags/web.txt', import.meta.url));

const SCHEMA = [
  "CREATE TABLE IF NOT EXISTS users (",
  "  id INTEGER PRIMARY KEY AUTOINCREMENT,",
  "  email TEXT NOT NULL UNIQUE COLLATE NOCASE,",
  "  password_hash TEXT NOT NULL,",
  "  first_name TEXT NOT NULL DEFAULT '',",
  "  last_name TEXT NOT NULL DEFAULT '',",
  "  address TEXT NOT NULL DEFAULT '',",
  "  phone_number TEXT NOT NULL DEFAULT '',",
  "  username TEXT NOT NULL DEFAULT '',",
  "  plan TEXT NOT NULL DEFAULT 'BASIC',",
  "  plan_status TEXT NOT NULL DEFAULT 'ACTIVE',",
  "  next_billing_date TEXT NOT NULL DEFAULT '',",
  "  trial_end_date TEXT NOT NULL DEFAULT '',",
  "  two_factor_auth_enabled INTEGER NOT NULL DEFAULT 0 CHECK (two_factor_auth_enabled IN (0, 1)),",
  "  role TEXT NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'admin')),",
  "  created_at TEXT NOT NULL",
  ");",
  "CREATE TABLE IF NOT EXISTS invoices (",
  "  id INTEGER PRIMARY KEY AUTOINCREMENT,",
  "  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,",
  "  invoice_number TEXT NOT NULL,",
  "  invoice_date TEXT NOT NULL,",
  "  amount REAL NOT NULL,",
  "  status TEXT NOT NULL,",
  "  UNIQUE(user_id, invoice_number)",
  ");",
  "CREATE INDEX IF NOT EXISTS invoices_user_date_idx ON invoices(user_id, invoice_date DESC);",
  "CREATE TABLE IF NOT EXISTS usage_records (",
  "  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,",
  "  period TEXT NOT NULL,",
  "  data_used REAL NOT NULL,",
  "  data_limit REAL NOT NULL,",
  "  updated_at TEXT NOT NULL",
  ");",
  "CREATE TABLE IF NOT EXISTS password_reset_tokens (",
  "  token TEXT PRIMARY KEY,",
  "  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,",
  "  expires_at INTEGER NOT NULL,",
  "  used_at INTEGER,",
  "  created_at TEXT NOT NULL",
  ");",
  "CREATE INDEX IF NOT EXISTS password_reset_user_idx ON password_reset_tokens(user_id, expires_at);",
  "CREATE TABLE IF NOT EXISTS two_factor_sessions (",
  "  token TEXT PRIMARY KEY,",
  "  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,",
  "  otp_hash TEXT NOT NULL,",
  "  expires_at INTEGER NOT NULL,",
  "  used_at INTEGER,",
  "  created_at TEXT NOT NULL",
  ");",
  "CREATE INDEX IF NOT EXISTS two_factor_user_idx ON two_factor_sessions(user_id, expires_at);",
  "CREATE TABLE IF NOT EXISTS mail_messages (",
  "  id INTEGER PRIMARY KEY AUTOINCREMENT,",
  "  to_email TEXT NOT NULL COLLATE NOCASE,",
  "  from_email TEXT NOT NULL,",
  "  subject TEXT NOT NULL,",
  "  body TEXT NOT NULL,",
  "  created_at TEXT NOT NULL",
  ");",
  "CREATE INDEX IF NOT EXISTS mail_messages_inbox_idx ON mail_messages(to_email, id DESC);"
].join('\n');

function readFlag(options) {
  const flagFile = options.flagFile || process.env.SPEEDNET_FLAG_FILE || DEFAULT_FLAG_FILE;
  const flag = options.flagValue
    ? String(options.flagValue).trim()
    : fs.readFileSync(flagFile, 'utf8').trim();
  if (!/^TTP\{[a-z2-7]{16}\}$/.test(flag)) {
    throw new Error('SpeedNet Web Flag is missing or malformed');
  }
  return flag;
}

function ensureUserColumn(db, name, definition) {
  const columns = db.prepare('PRAGMA table_info(users)').all();
  if (!columns.some((column) => column.name === name)) {
    db.exec('ALTER TABLE users ADD COLUMN ' + name + ' ' + definition);
  }
}

function seedAdmin(db) {
  const existing = db.prepare('SELECT id FROM users WHERE id = 1').get();
  if (existing) return;

  const randomPassword = randomBytes(32).toString('hex');
  const passwordHash = bcrypt.hashSync(randomPassword, 12);
  db.prepare(
    'INSERT INTO users (id, email, password_hash, first_name, last_name, address, phone_number, username, plan, plan_status, next_billing_date, trial_end_date, two_factor_auth_enabled, role, created_at) ' +
    'VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)'
  ).run(
    'admin@speednet.htb',
    passwordHash,
    'Arnold',
    'Robin',
    'West Land 123',
    '08718881012211',
    'admin',
    'BUSINESS',
    'ACTIVE',
    '2025-02-28',
    '',
    'admin',
    new Date().toISOString()
  );
}

function seedAdminInvoices(db, flag) {
  const rows = [
    ['INV-2025-001', '2025-01-30', 100, 'PENDING'],
    ['INV-2024-012', '2024-12-05', 1200, 'PAID'],
    ['INV-2024-011', '2024-11-15', 1100, 'PAID'],
    ['INV-2024-010', '2024-10-15', 1000, 'PAID'],
    ['INV-2024-009', '2024-09-10', 900, 'PAID'],
    ['INV-2024-008', '2024-08-15', 800, 'PAID'],
    ['INV-2024-007', '2024-07-30', 700, 'PAID'],
    ['INV-2024-006', '2024-06-25', 600, 'PAID'],
    ['INV-2024-005', '2024-05-15', 500, 'PAID'],
    [flag, '2024-04-05', 400, 'PAID'],
    ['INV-2024-003', '2024-03-15', 300, 'PAID']
  ];
  const insert = db.prepare(
    'INSERT OR IGNORE INTO invoices (user_id, invoice_number, invoice_date, amount, status) VALUES (1, ?, ?, ?, ?)'
  );
  const transaction = db.transaction(() => {
    for (const row of rows) insert.run(row[0], row[1], row[2], row[3]);
  });
  transaction();

  db.prepare(
    'INSERT OR IGNORE INTO usage_records (user_id, period, data_used, data_limit, updated_at) VALUES (1, ?, ?, ?, ?)'
  ).run('January 2025', 286.4, 500, new Date().toISOString());
}

export function seedCustomerBusinessData(db, userId) {
  db.prepare(
    'INSERT OR IGNORE INTO invoices (user_id, invoice_number, invoice_date, amount, status) VALUES (?, ?, ?, ?, ?)'
  ).run(userId, 'INV-2025-001', '2025-01-30', 100, 'PENDING');

  db.prepare(
    'INSERT OR IGNORE INTO invoices (user_id, invoice_number, invoice_date, amount, status) VALUES (?, ?, ?, ?, ?)'
  ).run(userId, 'INV-2024-012', '2024-12-05', 1200, 'PAID');

  db.prepare(
    'INSERT OR IGNORE INTO usage_records (user_id, period, data_used, data_limit, updated_at) VALUES (?, ?, ?, ?, ?)'
  ).run(userId, 'January 2025', 42.8, 500, new Date().toISOString());
}

export function addMail(db, message) {
  db.prepare(
    'INSERT INTO mail_messages (to_email, from_email, subject, body, created_at) VALUES (?, ?, ?, ?, ?)'
  ).run(
    String(message.to).toLowerCase(),
    message.from || 'noreply@speednet.htb',
    message.subject,
    message.body,
    new Date().toISOString()
  );
}

export function getPublicUser(row) {
  if (!row) return null;
  return {
    id: Number(row.id),
    email: row.email,
    firstName: row.first_name || '',
    lastName: row.last_name || '',
    address: row.address || '',
    phoneNumber: row.phone_number || '',
    username: row.username || '',
    plan: row.plan || 'BASIC',
    planStatus: row.plan_status || 'ACTIVE',
    nextBillingDate: row.next_billing_date || '',
    trialEndDate: row.trial_end_date || '',
    twoFactorAuthEnabled: Boolean(row.two_factor_auth_enabled)
  };
}

export function openDatabase(options = {}) {
  const filename = options.dbPath || process.env.SPEEDNET_DB_PATH || '/data/speednet.sqlite';
  if (filename !== ':memory:') fs.mkdirSync(path.dirname(filename), { recursive: true });

  const db = new Database(filename);
  db.pragma('foreign_keys = ON');
  db.pragma('journal_mode = WAL');
  db.pragma('synchronous = NORMAL');
  db.pragma('busy_timeout = 5000');
  db.exec(SCHEMA);
  ensureUserColumn(db, 'username', "TEXT NOT NULL DEFAULT ''");
  ensureUserColumn(db, 'plan', "TEXT NOT NULL DEFAULT 'BASIC'");
  ensureUserColumn(db, 'plan_status', "TEXT NOT NULL DEFAULT 'ACTIVE'");
  ensureUserColumn(db, 'next_billing_date', "TEXT NOT NULL DEFAULT ''");
  ensureUserColumn(db, 'trial_end_date', "TEXT NOT NULL DEFAULT ''");

  const flag = readFlag(options);
  seedAdmin(db);
  seedAdminInvoices(db, flag);
  return db;
}
