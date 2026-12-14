import test from 'node:test';
import assert from 'node:assert/strict';
import { hashPassword, verifyPassword } from '../src/password.js';

test('scrypt hashes verify only the original password', () => {
  const encoded = hashPassword('a-long-development-password-123');
  assert.match(encoded, /^scrypt\$/);
  assert.equal(verifyPassword('a-long-development-password-123', encoded), true);
  assert.equal(verifyPassword('a-different-password', encoded), false);
  assert.equal(verifyPassword('a-long-development-password-123', 'invalid'), false);
});
