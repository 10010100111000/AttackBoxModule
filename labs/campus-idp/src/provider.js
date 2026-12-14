import { generateKeyPairSync } from 'node:crypto';
import { chmodSync, existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import Provider from 'oidc-provider';
import adapter from './adapter.js';
import { findAccountById } from './db.js';

const issuer = process.env.ISSUER || 'http://id.campus.test';
const production = process.env.NODE_ENV === 'production';
const cookieSecure = process.env.COOKIE_SECURE === 'true';

if (production && !issuer.startsWith('https://')) {
  throw new Error('Production ISSUER must use HTTPS');
}
if (production && !cookieSecure) {
  throw new Error('COOKIE_SECURE=true is required in production');
}

const dataDirectory = resolve(process.env.DATA_DIR || './data');
mkdirSync(dataDirectory, { recursive: true, mode: 0o700 });
chmodSync(dataDirectory, 0o700);

function loadOrCreateJwks() {
  const keyPath = resolve(dataDirectory, 'oidc-signing-jwks.json');
  if (existsSync(keyPath)) {
    chmodSync(keyPath, 0o600);
    const parsed = JSON.parse(readFileSync(keyPath, 'utf8'));
    if (!Array.isArray(parsed.keys) || parsed.keys.length === 0) {
      throw new Error('Persisted OIDC JWKS is invalid');
    }
    return parsed;
  }

  const { privateKey } = generateKeyPairSync('rsa', {
    modulusLength: 3072,
    publicExponent: 0x10001,
  });
  const jwk = privateKey.export({ format: 'jwk' });
  jwk.use = 'sig';
  jwk.alg = 'RS256';
  jwk.kid = `campus-idp-${Date.now()}`;

  const temporaryPath = `${keyPath}.${process.pid}.tmp`;
  writeFileSync(temporaryPath, JSON.stringify({ keys: [jwk] }), { mode: 0o600, flag: 'wx' });
  renameSync(temporaryPath, keyPath);
  chmodSync(keyPath, 0o600);
  return { keys: [jwk] };
}

function requiredSecret(name) {
  const value = process.env[name];
  if (!value || value.length < 32 || value.startsWith('replace-with-')) {
    throw new Error(`${name} must be set to a random value of at least 32 characters`);
  }
  return value;
}

const cookieKeys = (process.env.COOKIE_SIGNING_KEYS || '')
  .split(',')
  .map((value) => value.trim())
  .filter(Boolean);

if (cookieKeys.some((key) => key.length < 32)) {
  throw new Error('Every COOKIE_SIGNING_KEYS entry must be at least 32 characters');
}
if (production && cookieKeys.length < 2) {
  throw new Error('Configure at least two COOKIE_SIGNING_KEYS for signing-key rotation');
}
if (!production && cookieKeys.length === 0) {
  cookieKeys.push('development-only-cookie-key-change-before-deployment-000000000000');
}

const clients = [
  {
    client_id: 'campushub-php',
    client_name: 'TTP大学统一信息门户',
    client_secret: requiredSecret('CAMPUSHUB_CLIENT_SECRET'),
    application_type: 'web',
    grant_types: ['authorization_code'],
    response_types: ['code'],
    redirect_uris: [process.env.CAMPUSHUB_REDIRECT_URI || 'http://hub.campus.test/oidc/callback'],
    post_logout_redirect_uris: [process.env.CAMPUSHUB_POST_LOGOUT_URI || 'http://hub.campus.test/'],
    token_endpoint_auth_method: 'client_secret_basic',
    id_token_signed_response_alg: 'RS256',
  },
  {
    client_id: 'campus-orientation-node',
    client_name: 'TTP大学迎新服务系统',
    client_secret: requiredSecret('ORIENTATION_CLIENT_SECRET'),
    application_type: 'web',
    grant_types: ['authorization_code'],
    response_types: ['code'],
    redirect_uris: [process.env.ORIENTATION_REDIRECT_URI || 'http://welcome.campus.test/oidc/callback'],
    post_logout_redirect_uris: [process.env.ORIENTATION_POST_LOGOUT_URI || 'http://welcome.campus.test/'],
    token_endpoint_auth_method: 'client_secret_basic',
    id_token_signed_response_alg: 'RS256',
  },
];

if (clients[0].client_secret === clients[1].client_secret) {
  throw new Error('Each RP must have an independent Client Secret');
}
if (production && clients.some((client) => [
  ...client.redirect_uris,
  ...client.post_logout_redirect_uris,
].some((uri) => !uri.startsWith('https://')))) {
  throw new Error('All production RP redirect and post-logout URIs must use HTTPS');
}

export const provider = new Provider(issuer, {
  adapter,
  clients,
  jwks: loadOrCreateJwks(),
  scopes: ['openid', 'profile', 'email'],
  claims: {
    email: ['email', 'email_verified'],
    profile: ['name', 'preferred_username'],
  },
  async findAccount(_ctx, accountId) {
    const account = findAccountById(accountId);
    if (!account || account.status !== 'active') return undefined;

    return {
      accountId: account.id,
      async claims() {
        return {
          sub: account.id,
          name: account.display_name,
          preferred_username: account.username,
          email: account.email || undefined,
          email_verified: Boolean(account.email_verified),
        };
      },
    };
  },
  interactions: {
    url(_ctx, interaction) {
      return `/interaction/${interaction.uid}`;
    },
  },
  features: {
    devInteractions: { enabled: false },
    revocation: { enabled: true },
    rpInitiatedLogout: { enabled: true },
  },
  cookies: {
    keys: cookieKeys,
    short: {
      secure: cookieSecure,
      httpOnly: true,
      sameSite: 'lax',
      signed: true,
    },
    long: {
      secure: cookieSecure,
      httpOnly: true,
      sameSite: 'lax',
      signed: true,
    },
  },
  responseTypes: ['code'],
  subjectTypes: ['public'],
  pkce: {
    required: true,
  },
  ttl: {
    AuthorizationCode: 60,
    Interaction: 10 * 60,
    Session: 8 * 60 * 60,
    Grant: 30 * 24 * 60 * 60,
    IdToken: 60 * 60,
    AccessToken: 60 * 60,
  },
});

provider.keys = cookieKeys;

if (process.env.TRUST_PROXY === 'true') {
  provider.proxy = true;
}

provider.on('server_error', (_ctx, error) => {
  console.error('[oidc-provider server_error]', error?.stack || error?.message || error);
});
provider.on('authorization.error', (_ctx, error) => {
  console.error('[oidc-provider authorization.error]', error?.message || error);
});

export { issuer };
