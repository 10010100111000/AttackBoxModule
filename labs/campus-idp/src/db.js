import { DatabaseSync } from 'node:sqlite';
import { chmodSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const databasePath = resolve(process.env.DATA_DIR || './data', 'identity.sqlite');
mkdirSync(dirname(databasePath), { recursive: true, mode: 0o700 });
chmodSync(dirname(databasePath), 0o700);

export const db = new DatabaseSync(databasePath);
chmodSync(databasePath, 0o600);
db.exec('PRAGMA foreign_keys = ON; PRAGMA journal_mode = WAL; PRAGMA busy_timeout = 5000;');

db.exec(`
  CREATE TABLE IF NOT EXISTS persons (
    id TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    email TEXT,
    email_verified INTEGER NOT NULL DEFAULT 0 CHECK (email_verified IN (0, 1)),
    created_at INTEGER NOT NULL
  );

  CREATE TABLE IF NOT EXISTS accounts (
    id TEXT PRIMARY KEY,
    person_id TEXT REFERENCES persons(id),
    username TEXT NOT NULL COLLATE NOCASE UNIQUE,
    status TEXT NOT NULL DEFAULT 'pending_activation'
      CHECK (status IN ('pending_activation', 'active', 'suspended', 'disabled')),
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL
  );

  CREATE TABLE IF NOT EXISTS credentials (
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    credential_type TEXT NOT NULL CHECK (credential_type IN ('password')),
    secret_hash TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    expires_at INTEGER,
    revoked_at INTEGER
  );
  CREATE INDEX IF NOT EXISTS credentials_account_type
    ON credentials(account_id, credential_type, revoked_at);

  CREATE TABLE IF NOT EXISTS external_identities (
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    issuer TEXT NOT NULL,
    subject TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    UNIQUE(issuer, subject)
  );

  CREATE TABLE IF NOT EXISTS organizations (
    id TEXT PRIMARY KEY,
    parent_id TEXT REFERENCES organizations(id),
    org_type TEXT NOT NULL,
    org_code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'
  );

  CREATE TABLE IF NOT EXISTS memberships (
    id TEXT PRIMARY KEY,
    person_id TEXT NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
    organization_id TEXT NOT NULL REFERENCES organizations(id),
    membership_type TEXT NOT NULL,
    valid_from INTEGER,
    valid_until INTEGER,
    status TEXT NOT NULL DEFAULT 'active'
  );
  CREATE INDEX IF NOT EXISTS memberships_person ON memberships(person_id, status);

  CREATE TABLE IF NOT EXISTS role_permissions (
    role_code TEXT NOT NULL,
    permission_code TEXT NOT NULL,
    PRIMARY KEY(role_code, permission_code)
  );

  CREATE TABLE IF NOT EXISTS role_assignments (
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    role_code TEXT NOT NULL,
    scope_type TEXT NOT NULL,
    scope_id TEXT NOT NULL,
    valid_from INTEGER,
    valid_until INTEGER,
    assigned_by TEXT REFERENCES accounts(id),
    revoked_at INTEGER
  );
  CREATE INDEX IF NOT EXISTS role_assignments_account
    ON role_assignments(account_id, revoked_at);

  CREATE TABLE IF NOT EXISTS oidc_artifacts (
    model TEXT NOT NULL,
    id TEXT NOT NULL,
    payload TEXT NOT NULL,
    expires_at INTEGER,
    uid TEXT,
    user_code TEXT,
    grant_id TEXT,
    consumed_at INTEGER,
    PRIMARY KEY(model, id)
  );
  CREATE INDEX IF NOT EXISTS oidc_artifacts_uid ON oidc_artifacts(model, uid);
  CREATE INDEX IF NOT EXISTS oidc_artifacts_user_code ON oidc_artifacts(model, user_code);
  CREATE INDEX IF NOT EXISTS oidc_artifacts_grant ON oidc_artifacts(model, grant_id);

  CREATE TABLE IF NOT EXISTS interaction_csrf (
    interaction_uid TEXT PRIMARY KEY,
    token_hash TEXT NOT NULL,
    expires_at INTEGER NOT NULL,
    consumed_at INTEGER
  );

  CREATE TABLE IF NOT EXISTS login_attempts (
    attempt_key TEXT PRIMARY KEY,
    failed_count INTEGER NOT NULL DEFAULT 0,
    window_started_at INTEGER NOT NULL,
    locked_until INTEGER,
    updated_at INTEGER NOT NULL
  );

  CREATE TABLE IF NOT EXISTS audit_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_account_id TEXT REFERENCES accounts(id),
    event_type TEXT NOT NULL,
    outcome TEXT NOT NULL,
    details_json TEXT NOT NULL DEFAULT '{}',
    created_at INTEGER NOT NULL
  );
  CREATE INDEX IF NOT EXISTS audit_events_created ON audit_events(created_at);
`);

export function findAccountById(accountId) {
  return db.prepare(`
    SELECT a.id, a.username, a.status, p.display_name, p.email, p.email_verified
    FROM accounts a
    JOIN persons p ON p.id = a.person_id
    WHERE a.id = ?
  `).get(accountId) || null;
}

export function findAccountByUsername(username) {
  return db.prepare(`
    SELECT a.id, a.username, a.status, p.display_name, p.email, p.email_verified
    FROM accounts a
    JOIN persons p ON p.id = a.person_id
    WHERE a.username = ? COLLATE NOCASE
  `).get(username) || null;
}

export function findPasswordCredential(accountId) {
  return db.prepare(`
    SELECT id, secret_hash
    FROM credentials
    WHERE account_id = ? AND credential_type = 'password'
      AND revoked_at IS NULL
      AND (expires_at IS NULL OR expires_at > ?)
    ORDER BY created_at DESC
    LIMIT 1
  `).get(accountId, Math.floor(Date.now() / 1000)) || null;
}

export function writeAudit(eventType, outcome, actorAccountId = null, details = {}) {
  db.prepare(`
    INSERT INTO audit_events(actor_account_id, event_type, outcome, details_json, created_at)
    VALUES (?, ?, ?, ?, ?)
  `).run(actorAccountId, eventType, outcome, JSON.stringify(details), Math.floor(Date.now() / 1000));
}
