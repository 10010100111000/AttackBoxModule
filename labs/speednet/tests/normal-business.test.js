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
  assert.equal(response.headers.get('x-powered-by'), 'Express');
  assert.deepEqual(await response.json(), { status: 'ok', database: 'ok' });
});

test('registration welcome, normal password recovery and own-account 2FA work through the test mailbox', async (t) => {
  const { baseUrl } = await startTestApp(t);
  const email = 'test@email.htb';
  const oldPassword = 'CustomerPass123!';
  const newPassword = 'RecoveredPass123!';

  const registration = await graph(
    baseUrl,
    'mutation($email:String!,$password:String!){register(email:$email,password:$password){token user{id email}}}',
    { email, password: oldPassword }
  );
  assert.equal(registration.register.user.email, email);

  async function mailbox() {
    const response = await fetch(baseUrl + '/emails/api/messages');
    assert.equal(response.status, 200);
    return (await response.json()).messages;
  }

  assert.match((await mailbox())[0].subject, /Welcome to SpeedNet/i);
  await graph(
    baseUrl,
    'mutation($email:String!){forgotPassword(email:$email)}',
    { email }
  );
  const resetMessage = (await mailbox()).find((message) => /password reset/i.test(message.subject));
  assert.ok(resetMessage, 'normal password recovery should actually deliver a reset message');
  const tokenMatch = resetMessage.body.match(/\/reset-password\?token=([a-f0-9-]{36})/i);
  assert.ok(tokenMatch, 'reset email should contain the actual recovery URL');
  assert.ok(
    resetMessage.body.includes(baseUrl + '/reset-password?token='),
    'password reset link must retain the external origin and port'
  );
  const result = await graph(
    baseUrl,
    'mutation($token:String!,$password:String!){resetPassword(token:$token,newPassword:$password)}',
    { token: tokenMatch[1], password: newPassword }
  );
  assert.equal(result.resetPassword, 'Password has been reset successfully');

  const login = await graph(
    baseUrl,
    'mutation($email:String!,$password:String!){login(email:$email,password:$password){token user{id}}}',
    { email, password: newPassword }
  );
  const enabled = await graph(
    baseUrl,
    'mutation($input:ProfileInput!){updateProfile(input:$input){twoFactorAuthEnabled}}',
    { input: { twoFactorAuthEnabled: true } },
    login.login.token
  );
  assert.equal(enabled.updateProfile.twoFactorAuthEnabled, true);

  const response = await fetch(baseUrl + '/graphql', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query: 'mutation($email:String!,$password:String!){login(email:$email,password:$password){token}}',
      variables: { email, password: newPassword }
    })
  });
  assert.equal(response.status, 200);
  const pending = await response.json();
  assert.equal(pending.data.login, null);
  assert.equal(pending.errors[0].extensions.code, 'UNAUTHENTICATED');
  const challengeToken = pending.errors[0].message.match(/^2FA_REQUIRED:([a-f0-9-]{36})$/i)?.[1];
  assert.ok(challengeToken, 'correct password should produce an account-bound 2FA challenge');

  const otpMessage = (await mailbox()).find((message) => /authentication code/i.test(message.subject));
  assert.ok(otpMessage);
  assert.equal(otpMessage.from, 'noreply@speednet.htb');
  const otp = otpMessage.body.match(/code is: ([0-9]{4})/)?.[1];
  assert.ok(otp);
  const verified = await graph(
    baseUrl,
    'mutation($token:String!,$otp:String!){verifyTwoFactor(token:$token,otp:$otp){token user{id email}}}',
    { token: challengeToken, otp }
  );
  assert.ok(verified.verifyTwoFactor.token);
  assert.equal(verified.verifyTwoFactor.user.email, email);
});

test('unknown account password reset returns the observed User not found error', async (t) => {
  const { baseUrl } = await startTestApp(t);
  const response = await fetch(baseUrl + '/graphql', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query: 'mutation{forgotPassword(email:"missing@example.test")}' })
  });
  assert.equal(response.status, 200);
  const result = await response.json();
  assert.equal(result.data, null);
  assert.match(result.errors[0].message, /User not found/);
});
