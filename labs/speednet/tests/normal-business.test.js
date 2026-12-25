import test from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { createApp } from '../server/app.js';

const TEST_FLAG = 'TTP{q7m2k5x3v6n4p2zc}';

async function startTestApp(t) {
  const runtime = await createApp({
    dbPath: ':memory:',
    flagValue: TEST_FLAG,
    jwtSecret: 'speednet-normal-business-test-secret'
  });
  const server = runtime.app.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  const baseUrl = 'http://127.0.0.1:' + address.port;

  t.after(async () => {
    await new Promise((resolve, reject) => {
      server.close((error) => error ? reject(error) : resolve());
    });
    await runtime.close();
  });

  return { baseUrl };
}

async function graph(baseUrl, query, variables = {}, token) {
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers.Authorization = token;
  const response = await fetch(baseUrl + '/graphql', {
    method: 'POST',
    headers,
    body: JSON.stringify({ query, variables })
  });
  const body = await response.json();
  assert.equal(response.status, 200, JSON.stringify(body));
  assert.equal(body.errors, undefined, JSON.stringify(body.errors));
  return body.data;
}

test('customer registration, profile, billing and usage use persistent business records', async (t) => {
  const { baseUrl } = await startTestApp(t);
  const registration = await graph(
    baseUrl,
    'mutation Register($email: String!, $password: String!, $firstName: String!, $lastName: String!) {' +
      ' register(email: $email, password: $password, firstName: $firstName, lastName: $lastName) {' +
      ' token user { id email firstName lastName } } }',
    {
      email: 'customer@example.test',
      password: 'CustomerPass123!',
      firstName: 'Casey',
      lastName: 'Customer'
    }
  );

  const session = registration.register;
  assert.equal(session.user.id, 2);
  assert.equal(session.user.email, 'customer@example.test');
  assert.ok(session.token);

  const profile = await graph(
    baseUrl,
    'query Profile($userId: Int!) { userProfile(userId: $userId) { id email firstName lastName address phoneNumber username dataUsage nextBillingDate plan planStatus trialEndDate twoFactorAuthEnabled } }',
    { userId: 2 },
    session.token
  );
  assert.equal(profile.userProfile.firstName, 'Casey');
  assert.equal(profile.userProfile.username, 'customer');
  assert.equal(profile.userProfile.plan, 'BASIC');
  assert.equal(profile.userProfile.planStatus, 'TRIAL');
  assert.equal(profile.userProfile.dataUsage, 42.8);

  const updated = await graph(
    baseUrl,
    'mutation Update($input: ProfileInput!) { updateProfile(input: $input) { id firstName lastName address phoneNumber twoFactorAuthEnabled } }',
    {
      input: {
        firstName: 'Casey',
        lastName: 'Example',
        address: '10 Example Street',
        phoneNumber: '5550100',
        twoFactorAuthEnabled: false
      }
    },
    session.token
  );
  assert.equal(updated.updateProfile.address, '10 Example Street');

  const billing = await graph(
    baseUrl,
    'query Billing { currentInvoice { id invoiceNumber date amount status } invoiceHistory { id invoiceNumber date amount status } }',
    {},
    session.token
  );
  assert.equal(billing.invoiceHistory.length, 2);
  assert.equal(billing.currentInvoice.invoiceNumber, 'INV-2025-001');

  const usage = await graph(
    baseUrl,
    'query Usage { dataUsageStats { period dataUsed dataLimit percentage } }',
    {},
    session.token
  );
  assert.equal(usage.dataUsageStats.period, 'January 2025');
  assert.equal(usage.dataUsageStats.dataLimit, 500);

  const download = await fetch(
    baseUrl + '/api/invoices/' + billing.currentInvoice.id + '/download',
    { headers: { Authorization: session.token } }
  );
  assert.equal(download.status, 200);
  assert.match(download.headers.get('content-type') || '', /text\/csv/);
  assert.match(await download.text(), /INV-2025-001/);
});

test('the test mailbox reads stored messages for the fixed test address only', async (t) => {
  const { baseUrl } = await startTestApp(t);
  const response = await fetch(baseUrl + '/emails/api/messages');
  assert.equal(response.status, 200);
  const body = await response.json();
  assert.deepEqual(body.messages, []);
});

test('health endpoint verifies the live database', async (t) => {
  const { baseUrl } = await startTestApp(t);
  const response = await fetch(baseUrl + '/healthz');
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), { status: 'ok', database: 'ok' });
});
