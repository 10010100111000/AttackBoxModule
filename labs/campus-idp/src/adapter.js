import { db } from './db.js';

const now = () => Math.floor(Date.now() / 1000);

export class SqliteAdapter {
  constructor(model) {
    this.model = model;
  }

  async upsert(id, payload, expiresIn) {
    const timestamp = now();
    const expiresAt = Number.isFinite(expiresIn) && expiresIn > 0
      ? timestamp + expiresIn
      : null;
    const uid = typeof payload.uid === 'string' ? payload.uid : null;
    const userCode = typeof payload.userCode === 'string' ? payload.userCode : null;
    const grantId = typeof payload.grantId === 'string' ? payload.grantId : null;
    const serialized = JSON.stringify(payload);

    if (this.model === 'ReplayDetection') {
      const result = db.prepare(`
        INSERT INTO oidc_artifacts(model, id, payload, expires_at, uid, user_code, grant_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(model, id) DO UPDATE SET
          payload = excluded.payload,
          expires_at = excluded.expires_at,
          uid = excluded.uid,
          user_code = excluded.user_code,
          grant_id = excluded.grant_id,
          consumed_at = NULL
        WHERE oidc_artifacts.expires_at IS NOT NULL
          AND oidc_artifacts.expires_at <= ?
      `).run(this.model, id, serialized, expiresAt, uid, userCode, grantId, timestamp);

      if (result.changes !== 1) {
        throw new Error('OIDC replay detection entry already exists and is not expired');
      }
      return;
    }

    db.prepare(`
      INSERT INTO oidc_artifacts(model, id, payload, expires_at, uid, user_code, grant_id, consumed_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, NULL)
      ON CONFLICT(model, id) DO UPDATE SET
        payload = excluded.payload,
        expires_at = excluded.expires_at,
        uid = excluded.uid,
        user_code = excluded.user_code,
        grant_id = excluded.grant_id,
        consumed_at = NULL
    `).run(this.model, id, serialized, expiresAt, uid, userCode, grantId);
  }

  async find(id) {
    const row = db.prepare(`
      SELECT payload, expires_at, consumed_at
      FROM oidc_artifacts
      WHERE model = ? AND id = ?
    `).get(this.model, id);

    if (!row) return undefined;
    if (row.expires_at !== null && row.expires_at <= now()) {
      await this.destroy(id);
      return undefined;
    }

    const payload = JSON.parse(row.payload);
    if (row.consumed_at !== null) payload.consumed = row.consumed_at;
    return payload;
  }

  async findByUserCode(userCode) {
    const row = db.prepare(`
      SELECT id FROM oidc_artifacts
      WHERE model = ? AND user_code = ?
        AND (expires_at IS NULL OR expires_at > ?)
      LIMIT 1
    `).get(this.model, userCode, now());
    return row ? this.find(row.id) : undefined;
  }

  async findByUid(uid) {
    const row = db.prepare(`
      SELECT id FROM oidc_artifacts
      WHERE model = ? AND uid = ?
        AND (expires_at IS NULL OR expires_at > ?)
      LIMIT 1
    `).get(this.model, uid, now());
    return row ? this.find(row.id) : undefined;
  }

  async consume(id) {
    const timestamp = now();
    const result = db.prepare(`
      UPDATE oidc_artifacts
      SET consumed_at = ?
      WHERE model = ? AND id = ?
        AND consumed_at IS NULL
        AND (expires_at IS NULL OR expires_at > ?)
    `).run(timestamp, this.model, id, timestamp);

    if (result.changes !== 1) {
      throw new Error('OIDC artifact is missing, expired, or already consumed');
    }
  }

  async destroy(id) {
    db.prepare('DELETE FROM oidc_artifacts WHERE model = ? AND id = ?')
      .run(this.model, id);
  }

  async revokeByGrantId(grantId) {
    db.prepare('DELETE FROM oidc_artifacts WHERE model = ? AND grant_id = ?')
      .run(this.model, grantId);
  }
}

export default (model) => new SqliteAdapter(model);
