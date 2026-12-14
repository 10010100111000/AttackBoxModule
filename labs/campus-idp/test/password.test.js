import test from 'node:test';
import assert from 'node:assert/strict';
import { hashPassword, verifyPassword } from '../src/password.js';

test('scrypt hashes verify only the original password', async () => {
  const encoded = await hashPassword('a-long-development-password-123');
  assert.match(encoded, /^scrypt\$/);
  assert.equal(await verifyPassword('a-long-development-password-123', encoded), true);
  assert.equal(await verifyPassword('a-different-password', encoded), false);
  assert.equal(await verifyPassword('a-long-development-password-123', 'invalid'), false);
});
