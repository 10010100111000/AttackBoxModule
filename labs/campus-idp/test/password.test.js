import { after, test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

process.env.DATA_DIR = mkdtempSync(join(tmpdir(), 'campus-idp-password-'));
const { hashPassword, verifyPassword } = await import('../src/password.js');
const { db } = await import('../src/db.js');
after(() => db.close());

test('scrypt hashes verify only the original password', async () => {
  const encoded = await hashPassword('a-long-development-password-123');
  assert.match(encoded, /^scrypt\$/);
  assert.equal(await verifyPassword('a-long-development-password-123', encoded), true);
  assert.equal(await verifyPassword('a-different-password', encoded), false);
  assert.equal(await verifyPassword('a-long-development-password-123', 'invalid'), false);
});
