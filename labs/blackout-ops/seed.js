'use strict';

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const sqlite3 = require('sqlite3').verbose();

const dbPath = process.env.DB_PATH || '/var/lib/blackout-ops/app.sqlite';
const adminEmail = process.env.ADMIN_EMAIL || 'admin@blackout.ttp';

fs.mkdirSync(path.dirname(dbPath), { recursive: true });

const db = new sqlite3.Database(dbPath);

function run(sql, params = []) {
  return new Promise((resolve, reject) => {
    db.run(sql, params, function (error) {
      if (error) return reject(error);
      resolve({ lastID: this.lastID, changes: this.changes });
    });
  });
}

function get(sql, params = []) {
  return new Promise((resolve, reject) => {
    db.get(sql, params, (error, row) => {
      if (error) return reject(error);
      resolve(row || null);
    });
  });
}

function all(sql, params = []) {
  return new Promise((resolve, reject) => {
    db.all(sql, params, (error, rows) => {
      if (error) return reject(error);
      resolve(rows || []);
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
    'id INTEGER PRIMARY KEY AUTOINCREMENT, filename TEXT NOT NULL, size INTEGER NOT NULL, ' +
    'uploadDate TEXT NOT NULL, uploadedBy INTEGER NOT NULL, ' +
    'FOREIGN KEY(uploadedBy) REFERENCES users(id))'
  );

  const uploadColumns = await all('PRAGMA table_info(uploads)');
  const uploadColumnNames = new Set(uploadColumns.map((column) => column.name));
  if (!uploadColumnNames.has('uploadedBy') ||
      !uploadColumnNames.has('uploadDate') ||
      !uploadColumnNames.has('size')) {
    await run('ALTER TABLE uploads RENAME TO uploads_legacy');
    await run(
      'CREATE TABLE uploads (' +
      'id INTEGER PRIMARY KEY AUTOINCREMENT, filename TEXT NOT NULL, size INTEGER NOT NULL, ' +
      'uploadDate TEXT NOT NULL, uploadedBy INTEGER NOT NULL, ' +
      'FOREIGN KEY(uploadedBy) REFERENCES users(id))'
    );

    if (uploadColumnNames.has('filename') &&
        uploadColumnNames.has('userId') &&
        uploadColumnNames.has('createdAt')) {
      await run(
        'INSERT INTO uploads(filename,size,uploadDate,uploadedBy) ' +
        'SELECT filename,0,createdAt,userId FROM uploads_legacy'
      );
    }
    await run('DROP TABLE uploads_legacy');
  }

  await run('CREATE INDEX IF NOT EXISTS idx_reports_submitted ON incident_reports(submittedAt)');
  await run('CREATE INDEX IF NOT EXISTS idx_uploads_filename ON uploads(filename)');
  await run('CREATE INDEX IF NOT EXISTS idx_uploads_user ON uploads(uploadedBy)');

  const existingAdmin = await get(
    "SELECT id FROM users WHERE role='admin' LIMIT 1"
  );

  if (!existingAdmin) {
    const adminPassword = crypto.randomBytes(32).toString('hex');
    await run(
      'INSERT INTO users(email,password,role,inviteCode,verified,createdAt) VALUES(?,?,?,?,?,?)',
      [adminEmail, adminPassword, 'admin', 'OPS-INITIALIZED', 1, new Date().toISOString()]
    );
  }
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
