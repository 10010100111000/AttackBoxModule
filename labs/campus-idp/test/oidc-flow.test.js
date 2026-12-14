import { after, test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { createHash, randomBytes } from 'node:crypto';

const dataDirectory = mkdtempSync(join(tmpdir(), 'campus-idp-flow-'));
const port = await new Promise((resolve, reject) => {
  const net = import('node:net').then(({ createServer }) => {
    const probe = createServer();
    probe.once('error', reject);
    probe.listen(0, '127.0.0.1', () => {
      const value = probe.address().port;
      probe.close(() => resolve(value));
    });
  });
});

const issuer = `http://127.0.0.1:${port}`;
const redirectUri = `http://127.0.0.1:${port}/test-rp/callback`;
const clientId = 'campushub-php';
const clientSecret = randomBytes(48).toString('base64url');
const verifier = randomBytes(32).toString('base64url');
const challenge = createHash('sha256').update(verifier).digest('base64url');
const password = 'campus-idp-integration-password';
const env = {
  ...process.env,
  NODE_ENV: 'development',
  PORT: String(port),
  ISSUER: issuer,
  DATA_DIR: dataDirectory,
  COOKIE_SECURE: 'false',
  TRUST_PROXY: 'false',
  COOKIE_SIGNING_KEYS: randomBytes(48).toString('base64url'),
  RATE_LIMIT_PEPPER: randomBytes(48).toString('base64url'),
  CAMPUSHUB_CLIENT_SECRET: clientSecret,
  ORIENTATION_CLIENT_SECRET: randomBytes(48).toString('base64url'),
  CAMPUSHUB_REDIRECT_URI: redirectUri,
  CAMPUSHUB_POST_LOGOUT_URI: `${issuer}/`,
  ORIENTATION_REDIRECT_URI: `${issuer}/orientation/callback`,
  ORIENTATION_POST_LOGOUT_URI: `${issuer}/orientation/`,
  CAMPUS_SEED_PASSWORD: password,
};

const seed = spawnSync(process.execPath, ['--experimental-sqlite', 'scripts/seed-dev.js'], {
  cwd: process.cwd(),
  env,
  encoding: 'utf8',
});
if (seed.status !== 0) {
  throw new Error(`Campus IDP seed failed: ${seed.stderr || seed.stdout}`);
}

let child;
let providerOutput = '';
let cookieHeader = '';

function updateCookies(headers) {
  const cookies = new Map(cookieHeader.split('; ').filter(Boolean).map((item) => {
    const separator = item.indexOf('=');
    return [item.slice(0, separator), item.slice(separator + 1)];
  }));
  const values = typeof headers.getSetCookie === 'function'
    ? headers.getSetCookie()
    : [headers.get('set-cookie')].filter(Boolean);

  for (const value of values) {
    const pair = value.split(';', 1)[0];
    const separator = pair.indexOf('=');
    if (separator < 1) continue;
    const name = pair.slice(0, separator);
    const content = pair.slice(separator + 1);
    if (!content) cookies.delete(name);
    else cookies.set(name, content);
  }
  cookieHeader = [...cookies].map(([name, value]) => `${name}=${value}`).join('; ');
}

async function startProvider() {
  child = spawn(process.execPath, ['--experimental-sqlite', 'src/server.js'], {
    cwd: process.cwd(),
    env,
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  child.stdout.on('data', (chunk) => { providerOutput += chunk.toString(); });
  child.stderr.on('data', (chunk) => { providerOutput += chunk.toString(); });

  for (let attempt = 0; attempt < 80; attempt += 1) {
    if (child.exitCode !== null) throw new Error(`Campus IDP exited early: ${providerOutput}`);
    try {
      const response = await fetch(`${issuer}/health`);
      if (response.ok) return;
    } catch {
      // The server is still starting.
    }
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  throw new Error(`Campus IDP did not become healthy: ${providerOutput}`);
}

async function stopProvider() {
  if (!child || child.exitCode !== null) return;
  const current = child;
  const exited = new Promise((resolve) => current.once('exit', resolve));
  current.kill('SIGTERM');
  await Promise.race([exited, new Promise((resolve) => setTimeout(resolve, 5000))]);
  if (current.exitCode === null) current.kill('SIGKILL');
}

function csrfFrom(html) {
  const match = html.match(/name="_csrf" value="([^"]+)"/);
  assert.ok(match, 'interaction page must include a CSRF token');
  return match[1];
}

async function postInteraction(path, csrf, fields = {}) {
  const body = new URLSearchParams({ _csrf: csrf, ...fields });
  const response = await fetch(`${issuer}${path}`, {
    method: 'POST',
    redirect: 'manual',
    headers: {
      Origin: issuer,
      Cookie: cookieHeader,
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body,
  });
  updateCookies(response.headers);
  return response;
}

after(async () => {
  await stopProvider();
});

test('OIDC Authorization Code + PKCE works and signing keys survive restart', async () => {
  await startProvider();

  const discoveryResponse = await fetch(`${issuer}/.well-known/openid-configuration`);
  assert.equal(discoveryResponse.status, 200);
  const discovery = await discoveryResponse.json();
  assert.equal(discovery.issuer, issuer);
  assert.ok(discovery.authorization_endpoint);
  assert.ok(discovery.token_endpoint);
  assert.ok(discovery.jwks_uri);
  assert.ok(discovery.code_challenge_methods_supported.includes('S256'));

  const jwksResponse = await fetch(discovery.jwks_uri);
  assert.equal(jwksResponse.status, 200);
  const jwks = await jwksResponse.json();
  assert.ok(jwks.keys.some((key) => key.use === 'sig' && key.alg === 'RS256'));
  const signingKid = jwks.keys.find((key) => key.use === 'sig' && key.alg === 'RS256').kid;

  const state = randomBytes(24).toString('base64url');
  const nonce = randomBytes(24).toString('base64url');
  const authorization = new URL(discovery.authorization_endpoint);
  authorization.search = new URLSearchParams({
    client_id: clientId,
    redirect_uri: redirectUri,
    response_type: 'code',
    scope: 'openid profile email',
    state,
    nonce,
    code_challenge: challenge,
    code_challenge_method: 'S256',
  }).toString();

  const authorizeResponse = await fetch(authorization, { redirect: 'manual' });
  if (![302, 303].includes(authorizeResponse.status)) {
    const errorBody = await authorizeResponse.text();
    assert.fail(`Authorization endpoint returned ${authorizeResponse.status}: ${errorBody}; provider logs: ${providerOutput}`);
  }
  updateCookies(authorizeResponse.headers);
  let next = new URL(authorizeResponse.headers.get('location'), issuer);
  assert.equal(next.origin, issuer);

  const loginPageResponse = await fetch(next, { headers: { Cookie: cookieHeader } });
  updateCookies(loginPageResponse.headers);
  assert.equal(loginPageResponse.status, 200);
  const loginHtml = await loginPageResponse.text();
  assert.match(loginHtml, /统一身份认证/);
  const loginCsrf = csrfFrom(loginHtml);

  const loginResponse = await postInteraction(next.pathname + next.search + '/login', loginCsrf, {
    username: 'student.demo',
    password,
  });
  assert.ok([302, 303].includes(loginResponse.status));
  next = new URL(loginResponse.headers.get('location'), issuer);

  for (let step = 0; step < 8 && next.origin === issuer; step += 1) {
    if (next.pathname.startsWith('/auth/')) {
      const resumeResponse = await fetch(next, {
        redirect: 'manual',
        headers: { Cookie: cookieHeader },
      });
      updateCookies(resumeResponse.headers);
      assert.ok([302, 303].includes(resumeResponse.status));
      next = new URL(resumeResponse.headers.get('location'), issuer);
      continue;
    }

    if (next.pathname.startsWith('/interaction/')) {
      const pageResponse = await fetch(next, { headers: { Cookie: cookieHeader } });
      updateCookies(pageResponse.headers);
      assert.equal(pageResponse.status, 200);
      const html = await pageResponse.text();
      if (html.includes('/confirm')) {
        const consentCsrf = csrfFrom(html);
        const consentResponse = await postInteraction(next.pathname + '/confirm', consentCsrf);
        assert.ok([302, 303].includes(consentResponse.status));
        next = new URL(consentResponse.headers.get('location'), issuer);
        continue;
      }
      throw new Error('Unexpected OIDC interaction after login');
    }
    break;
  }

  assert.equal(next.origin, new URL(redirectUri).origin);
  assert.equal(next.pathname, new URL(redirectUri).pathname);
  assert.equal(next.searchParams.get('state'), state);
  const code = next.searchParams.get('code');
  assert.ok(code, 'authorization response must include a code');

  const tokenResponse = await fetch(discovery.token_endpoint, {
    method: 'POST',
    headers: {
      Authorization: `Basic ${Buffer.from(`${clientId}:${clientSecret}`).toString('base64')}`,
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: new URLSearchParams({
      grant_type: 'authorization_code',
      code,
      redirect_uri: redirectUri,
      code_verifier: verifier,
    }),
  });
  assert.equal(tokenResponse.status, 200);
  const tokens = await tokenResponse.json();
  assert.ok(tokens.access_token);
  assert.ok(tokens.id_token);

  const idTokenPayload = JSON.parse(Buffer.from(tokens.id_token.split('.')[1], 'base64url').toString('utf8'));
  assert.equal(idTokenPayload.iss, issuer);
  assert.equal(idTokenPayload.aud, clientId);
  assert.equal(idTokenPayload.name, '林知远');
  const userinfoResponse = await fetch(discovery.userinfo_endpoint, {
    headers: { Authorization: `Bearer ${tokens.access_token}` },
  });
  assert.equal(userinfoResponse.status, 200);
  const userinfo = await userinfoResponse.json();
  assert.equal(userinfo.sub, idTokenPayload.sub);
  assert.equal(userinfo.preferred_username, 'student.demo');
  assert.equal(idTokenPayload.nonce, nonce);

  const replayResponse = await fetch(discovery.token_endpoint, {
    method: 'POST',
    headers: {
      Authorization: `Basic ${Buffer.from(`${clientId}:${clientSecret}`).toString('base64')}`,
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: new URLSearchParams({
      grant_type: 'authorization_code',
      code,
      redirect_uri: redirectUri,
      code_verifier: verifier,
    }),
  });
  assert.equal(replayResponse.status, 400, 'authorization code must not be redeemable twice');

  await stopProvider();
  await startProvider();
  const restartedDiscovery = await fetch(`${issuer}/.well-known/openid-configuration`).then((response) => response.json());
  const restartedJwks = await fetch(restartedDiscovery.jwks_uri).then((response) => response.json());
  assert.ok(restartedJwks.keys.some((key) => key.kid === signingKid), 'signing key must persist across restart');
});
