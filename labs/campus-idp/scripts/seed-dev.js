import 'dotenv/config';
import { randomUUID } from 'node:crypto';
import { db } from '../src/db.js';
import { hashPassword } from '../src/password.js';

const password = process.env.CAMPUS_SEED_PASSWORD;
if (!password || password.length < 14 || password.startsWith('replace-with-')) {
  console.error('Set CAMPUS_SEED_PASSWORD to a development-only password of at least 14 characters.');
  process.exit(1);
}

const now = Math.floor(Date.now() / 1000);
const demos = [
  { username: 'student.demo', displayName: '林知远', email: 'student.demo@campus.test', role: 'student' },
  { username: 'teacher.demo', displayName: '王老师', email: 'teacher.demo@campus.test', role: 'teacher' },
];

const insertPerson = db.prepare(`
  INSERT INTO persons(id, display_name, email, email_verified, created_at)
  VALUES (?, ?, ?, 0, ?)
`);
const insertAccount = db.prepare(`
  INSERT INTO accounts(id, person_id, username, status, created_at, updated_at)
  VALUES (?, ?, ?, 'active', ?, ?)
`);
const insertCredential = db.prepare(`
  INSERT INTO credentials(id, account_id, credential_type, secret_hash, created_at)
  VALUES (?, ?, 'password', ?, ?)
`);
const insertRole = db.prepare(`
  INSERT INTO role_assignments(id, account_id, role_code, scope_type, scope_id, valid_from)
  VALUES (?, ?, ?, 'university', 'TTP', ?)
`);

db.exec('BEGIN IMMEDIATE');
try {
  for (const demo of demos) {
    const existing = db.prepare('SELECT id FROM accounts WHERE username = ? COLLATE NOCASE').get(demo.username);
    if (existing) {
      console.log(`Skipped existing account: ${demo.username}`);
      continue;
    }
    const personId = randomUUID();
    const accountId = randomUUID();
    insertPerson.run(personId, demo.displayName, demo.email, now);
    insertAccount.run(accountId, personId, demo.username, now, now);
    insertCredential.run(randomUUID(), accountId, await hashPassword(password), now);
    insertRole.run(randomUUID(), accountId, demo.role, now);
    console.log(`Created development account: ${demo.username} (${accountId})`);
  }
  db.exec('COMMIT');
} catch (error) {
  db.exec('ROLLBACK');
  throw error;
}
db.close();
