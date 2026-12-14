import { after, test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

process.env.DATA_DIR = mkdtempSync(join(tmpdir(), 'campus-idp-adapter-'));
const { default: adapterFactory } = await import('../src/adapter.js');
const { db } = await import('../src/db.js');
after(() => db.close());

test('adapter persists payloads and marks consumed artifacts', async () => {
  const adapter = adapterFactory('TestArtifact');
  const payload = { kind: 'TestArtifact', accountId: 'account-1', grantId: 'grant-1' };

  await adapter.upsert('artifact-1', payload, 60);
  assert.deepEqual(await adapter.find('artifact-1'), payload);

  await adapter.consume('artifact-1');
  const consumed = await adapter.find('artifact-1');
  assert.equal(consumed.consumed > 0, true);
  await assert.rejects(() => adapter.consume('artifact-1'), /missing, expired, or already consumed/);

  await adapter.revokeByGrantId('grant-1');
  assert.equal(await adapter.find('artifact-1'), undefined);
});

test('replay detection refuses an unexpired duplicate identifier', async () => {
  const adapter = adapterFactory('ReplayDetection');
  await adapter.upsert('nonce-1', { kind: 'ReplayDetection' }, 60);
  await assert.rejects(
    () => adapter.upsert('nonce-1', { kind: 'ReplayDetection' }, 60),
    /already exists and is not expired/,
  );
});

test('destroy removes only the selected model instance', async () => {
  const adapter = adapterFactory('DestroyTest');
  await adapter.upsert('same-id', { value: 'kept' }, 60);
  await adapter.destroy('same-id');
  assert.equal(await adapter.find('same-id'), undefined);
});
