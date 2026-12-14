import 'dotenv/config';
import Koa from 'koa';
import Router from '@koa/router';
import bodyParser from 'koa-bodyparser';
import mount from 'koa-mount';
import serve from 'koa-static';
import { resolve } from 'node:path';
import { createHash, randomBytes } from 'node:crypto';
import { db, findAccountByUsername, findPasswordCredential, writeAudit } from './db.js';
import { clearLoginFailures, DUMMY_PASSWORD_HASH, isLoginRateLimited, recordLoginFailure, verifyPassword } from './password.js';
import { issuer, provider } from './provider.js';

const app = new Koa();
app.keys = provider.keys;
const router = new Router();
const timestamp = () => Math.floor(Date.now() / 1000);
const sha256 = (value) => createHash('sha256').update(value).digest('hex');

app.proxy = process.env.TRUST_PROXY === 'true';
if (process.env.NODE_ENV === 'production' && !app.proxy) {
  throw new Error('Production deployment must use a trusted TLS-terminating reverse proxy (TRUST_PROXY=true)');
}
app.use(async (ctx, next) => {
  ctx.set('cache-control', 'no-store');
  ctx.set('x-content-type-options', 'nosniff');
  ctx.set('referrer-policy', 'no-referrer');
  ctx.set('x-frame-options', 'DENY');
  ctx.set('content-security-policy', "default-src 'self'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'");
  if (process.env.NODE_ENV === 'production' && !ctx.secure) {
    ctx.status = 400;
    ctx.body = 'HTTPS is required';
    return;
  }
  await next();
});

router.get('/health', (ctx) => {
  db.prepare('SELECT 1').get();
  ctx.body = { status: 'ok', service: 'campus-idp' };
});

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (character) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[character]);
}

function createInteractionCsrf(uid) {
  const token = randomBytes(32).toString('base64url');
  db.prepare(`
    INSERT INTO interaction_csrf(interaction_uid, token_hash, expires_at, consumed_at)
    VALUES (?, ?, ?, NULL)
    ON CONFLICT(interaction_uid) DO UPDATE SET
      token_hash = excluded.token_hash,
      expires_at = excluded.expires_at,
      consumed_at = NULL
  `).run(uid, sha256(token), timestamp() + 10 * 60);
  return token;
}

function assertSameOrigin(ctx) {
  const origin = ctx.get('origin');
  if (!origin || origin !== new URL(issuer).origin) ctx.throw(403, '请求来源校验失败');
}

function consumeInteractionCsrf(uid, token) {
  if (typeof token !== 'string' || token.length < 32 || token.length > 128) return false;
  const result = db.prepare(`
    UPDATE interaction_csrf
    SET consumed_at = ?
    WHERE interaction_uid = ?
      AND token_hash = ?
      AND consumed_at IS NULL
      AND expires_at > ?
  `).run(timestamp(), uid, sha256(token), timestamp());
  return result.changes === 1;
}

function pageShell(title, content) {
  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${escapeHtml(title)} - TTP大学统一身份认证</title>
<link rel="stylesheet" href="/campus-idp.css">
</head>
<body>
<header class="topbar"><div class="brand"><span class="seal">T</span><span><strong>TTP大学</strong><small>统一身份认证平台</small></span></div><a href="/">认证中心</a></header>
<main class="page">${content}</main>
<footer>版权所有 © 2026 TTP大学　信息化建设与管理中心</footer>
</body></html>`;
}

async function renderLogin(ctx, details, message = '') {
  const { uid, params } = details;
  const csrf = createInteractionCsrf(uid);
  const client = await provider.Client.find(params.client_id);
  ctx.type = 'html';
  ctx.body = pageShell('用户登录', `
<section class="login-card">
  <div class="eyebrow">校园统一身份认证</div>
  <h1>统一身份认证</h1>
  <p class="muted">请使用校园统一身份账号登录</p>
  ${message ? `<div class="error" role="alert">${escapeHtml(message)}</div>` : ''}
  <div class="client-note">正在登录：<strong>${escapeHtml(client?.clientName || client?.clientId || params.client_id)}</strong></div>
  <form method="post" action="/interaction/${encodeURIComponent(uid)}/login" autocomplete="on">
    <input type="hidden" name="_csrf" value="${csrf}">
    <label for="username">学号 / 工号 / 统一身份账号</label>
    <input id="username" name="username" autocomplete="username" maxlength="128" required autofocus>
    <label for="password">密码</label>
    <input id="password" name="password" type="password" autocomplete="current-password" required>
    <div class="form-row"><label class="remember"><input type="checkbox" name="remember" value="yes"> 保持登录状态</label><a href="/help">登录帮助</a></div>
    <button type="submit">登 录</button>
  </form>
  <p class="help-text">首次使用或忘记密码？请联系学院或信息化服务中心。</p>
</section>`);
}

async function renderConsent(ctx, details) {
  const { uid, params, prompt } = details;
  const csrf = createInteractionCsrf(uid);
  const client = await provider.Client.find(params.client_id);
  const scopes = (prompt.details.missingOIDCScope || []).filter((scope) => scope !== 'openid');
  const claims = prompt.details.missingOIDCClaims || [];
  const scopeLabels = { profile: '基本个人资料', email: '电子邮箱信息' };
  const claimLabels = { name: '姓名', preferred_username: '校园账号', email: '电子邮箱', email_verified: '邮箱验证状态' };
  const items = [
    ...scopes.map((scope) => scopeLabels[scope] || `其他访问范围：${escapeHtml(scope)}`),
    ...claims.map((claim) => claimLabels[claim] || `个人信息：${escapeHtml(claim)}`),
  ];
  ctx.type = 'html';
  ctx.body = pageShell('授权确认', `
<section class="login-card">
  <div class="eyebrow">校园应用授权确认</div>
  <h1>授权确认</h1>
  <p class="muted"><strong>${escapeHtml(client?.clientName || client?.clientId || params.client_id)}</strong> 请求访问以下信息：</p>
  <ul class="scope-list">${items.length ? items.map((item) => `<li>${item}</li>`).join('') : '<li>基本身份标识</li>'}</ul>
  <form method="post" action="/interaction/${encodeURIComponent(uid)}/confirm">
    <input type="hidden" name="_csrf" value="${csrf}">
    <button type="submit">同意并继续</button>
  </form>
  <form method="post" action="/interaction/${encodeURIComponent(uid)}/abort" class="cancel-form"><input type="hidden" name="_csrf" value="${csrf}"><button type="submit" class="secondary-button">拒绝本次授权</button></form>
</section>`);
}

router.get('/interaction/:uid', async (ctx) => {
  const details = await provider.interactionDetails(ctx.req, ctx.res);
  if (details.prompt.name === 'login') return renderLogin(ctx, details);
  if (details.prompt.name === 'consent') return renderConsent(ctx, details);
  ctx.throw(400, '暂不支持此认证交互');
});

router.post('/interaction/:uid/login', bodyParser({
  enableTypes: ['form'],
  formLimit: '16kb',
}), async (ctx) => {
  const details = await provider.interactionDetails(ctx.req, ctx.res);
  if (details.prompt.name !== 'login') ctx.throw(400, '当前交互不是登录请求');

  const uid = ctx.params.uid;
  assertSameOrigin(ctx);
  const body = ctx.request.body || {};
  if (!consumeInteractionCsrf(uid, body._csrf)) ctx.throw(403, '页面已过期，请重新发起登录');

  const username = String(body.username || '').trim();
  const password = String(body.password || '');
  const ipAddress = ctx.request.ip;

  if (!username || username.length > 128 || password.length > 1024) {
    return renderLogin(ctx, details, '账号或密码不正确');
  }

  if (isLoginRateLimited(username, ipAddress)) {
    writeAudit('login', 'rate_limited', null, { username });
    return renderLogin(ctx, details, '尝试次数过多，请稍后再试');
  }

  const account = findAccountByUsername(username);
  const credential = account?.status === 'active' ? findPasswordCredential(account.id) : null;
  const dummyHash = await DUMMY_PASSWORD_HASH;
  const passwordMatches = await verifyPassword(password, credential?.secret_hash || dummyHash);
  const valid = Boolean(account && account.status === 'active' && credential && passwordMatches);

  if (!valid) {
    recordLoginFailure(username, ipAddress);
    writeAudit('login', 'failure', account?.id || null, { username });
    return renderLogin(ctx, details, '账号或密码不正确');
  }

  clearLoginFailures(username, ipAddress);
  writeAudit('login', 'success', account.id);
  const result = {
    login: {
      accountId: account.id,
      acr: 'urn:ttp:campus:loa:1',
      amr: ['pwd'],
      remember: body.remember === 'yes',
      ts: timestamp(),
    },
  };
  return provider.interactionFinished(ctx.req, ctx.res, result, {
    mergeWithLastSubmission: false,
  });
});

router.post('/interaction/:uid/confirm', bodyParser({
  enableTypes: ['form'],
  formLimit: '16kb',
}), async (ctx) => {
  const details = await provider.interactionDetails(ctx.req, ctx.res);
  if (details.prompt.name !== 'consent') ctx.throw(400, '当前交互不是授权请求');
  assertSameOrigin(ctx);
  if (!consumeInteractionCsrf(ctx.params.uid, ctx.request.body?._csrf)) {
    ctx.throw(403, '页面已过期，请重新发起授权');
  }

  const { params, session, prompt } = details;
  let grantId = details.grantId;
  const grant = grantId
    ? await provider.Grant.find(grantId)
    : new provider.Grant({ accountId: session.accountId, clientId: params.client_id });

  if (!grant) ctx.throw(400, '授权记录不存在');
  if (prompt.details.missingOIDCScope?.length) {
    grant.addOIDCScope(prompt.details.missingOIDCScope.join(' '));
  }
  if (prompt.details.missingOIDCClaims?.length) {
    grant.addOIDCClaims(prompt.details.missingOIDCClaims);
  }
  if (prompt.details.missingResourceScopes) {
    for (const [indicator, scopes] of Object.entries(prompt.details.missingResourceScopes)) {
      grant.addResourceScope(indicator, scopes.join(' '));
    }
  }

  grantId = await grant.save();
  const consent = details.grantId ? {} : { grantId };
  return provider.interactionFinished(ctx.req, ctx.res, { consent }, {
    mergeWithLastSubmission: true,
  });
});

router.post('/interaction/:uid/abort', bodyParser({ enableTypes: ['form'], formLimit: '16kb' }), async (ctx) => {
  const details = await provider.interactionDetails(ctx.req, ctx.res);
  if (details.prompt.name !== 'consent') ctx.throw(400, '当前交互不是授权请求');
  assertSameOrigin(ctx);
  if (!consumeInteractionCsrf(ctx.params.uid, ctx.request.body?._csrf)) ctx.throw(403, '页面已过期，请重新发起授权');
  const result = { error: 'access_denied', error_description: '用户拒绝本次授权' };
  return provider.interactionFinished(ctx.req, ctx.res, result, {
    mergeWithLastSubmission: false,
  });
});

router.get('/help', (ctx) => {
  ctx.type = 'html';
  ctx.body = pageShell('登录帮助', '<section class="login-card"><h1>登录帮助</h1><p>如无法登录，请联系所在学院或信息化建设与管理中心核验账号状态。</p><a href="/">返回</a></section>');
});

router.get('/', (ctx) => {
  ctx.type = 'html';
  ctx.body = pageShell('认证中心', '<section class="login-card"><h1>统一身份认证中心</h1><p class="muted">TTP大学校园统一身份认证服务。</p><p>请从学校门户或已接入的校园应用发起登录。</p></section>');
});

app.use(serve(resolve('public')));
app.use(router.routes());
app.use(router.allowedMethods());
app.use(mount(provider));

app.on('error', (error) => {
  console.error('[campus-idp]', error.message);
});

const port = Number(process.env.PORT || 8081);
const server = app.listen(port, '0.0.0.0', () => {
  console.log(`Campus IDP listening on port ${port}; issuer=${issuer}`);
});

function shutdown() {
  server.close(() => {
    db.close();
    process.exit(0);
  });
}
process.on('SIGTERM', shutdown);
process.on('SIGINT', shutdown);
