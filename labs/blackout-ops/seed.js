'use strict';

const fs = require('fs');
const path = require('path');
const sqlite3 = require('sqlite3').verbose();

const dbPath = process.env.DB_PATH || '/var/lib/blackout-ops/app.sqlite';
fs.mkdirSync(path.dirname(dbPath), { recursive: true });

const admin = JSON.parse(fs.readFileSync('/opt/blackout/seeds/admin.json', 'utf8'));
const db = new sqlite3.Database(dbPath);

function run(sql, params = []) {
  return new Promise((resolve, reject) => {
    db.run(sql, params, function (error) {
      if (error) return reject(error);
      resolve({ lastID: this.lastID, changes: this.changes });
    });
  });
}

async function seed() {
  await run('PRAGMA journal_mode=WAL');
  await run('PRAGMA foreign_keys=ON');

  await run(
    'CREATE TABLE IF NOT EXISTS users (' +
    'id INTEGER PRIMARY KEY AUTOINCREMENT, ' +
    'email TEXT NOT NULL UNIQUE, password TEXT NOT NULL, role TEXT NOT NULL, ' +
    'inviteCode TEXT NOT NULL, verified INTEGER NOT NULL DEFAULT 0, createdAt TEXT NOT NULL)'
  );

  await run(
    'CREATE TABLE IF NOT EXISTS incident_reports (' +
    'id INTEGER PRIMARY KEY AUTOINCREMENT, userId INTEGER NOT NULL, title TEXT NOT NULL, ' +
    'details TEXT NOT NULL, evidenceUrl TEXT, submittedAt TEXT NOT NULL, ' +
    'status TEXT NOT NULL DEFAULT "PENDING", ' +
    'FOREIGN KEY(userId) REFERENCES users(id))'
  );

  await run(
    'CREATE TABLE IF NOT EXISTS uploads (' +
    'id INTEGER PRIMARY KEY AUTOINCREMENT, userId INTEGER NOT NULL, filename TEXT NOT NULL, ' +
    'mimeType TEXT NOT NULL, createdAt TEXT NOT NULL, ' +
    'FOREIGN KEY(userId) REFERENCES users(id))'
  );

  await run('CREATE INDEX IF NOT EXISTS idx_reports_submitted ON incident_reports(submittedAt)');
  await run('CREATE INDEX IF NOT EXISTS idx_uploads_user ON uploads(userId)');

  await run(
    'INSERT OR IGNORE INTO users(email,password,role,inviteCode,verified,createdAt) VALUES(?,?,?,?,?,?)',
    [admin.email, admin.password, 'admin', 'OPS-INITIALIZED', 1, new Date().toISOString()]
  );
}

seed()
  .then(() => new Promise((resolve, reject) => {
    db.close((error) => error ? reject(error) : resolve());
  }))
  .then(() => console.log('Blackout Ops database seeded'))
  .catch((error) => {
    console.error('Blackout Ops seed failed:', error.message);
    process.exit(1);
  });
