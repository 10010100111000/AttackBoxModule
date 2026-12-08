const fs = require('fs');
const { chromium } = require('playwright-core');

const SPA = 'http://internal.graph.trytopwn.test';
const API = 'http://internal-api.graph.trytopwn.test';
const ADMIN_EMAIL = process.env.OVERGRAPH_ADMIN_EMAIL || 'larry@graph.trytopwn.test';
const ADMIN_PASSWORD = fs.readFileSync(
  process.env.OVERGRAPH_ADMIN_PASSWORD_FILE || '/var/lib/overgraph/admin-password',
  'utf8'
).trim();
const ADMIN_FLAG = fs.readFileSync(
  process.env.OVERGRAPH_ADMIN_FLAG_FILE || '/opt/overgraph/bot-seeds/admin_console.txt',
  'utf8'
).trim();
const READY_FILE = process.env.OVERGRAPH_READY_FILE || '/run/overgraph/bot.ready';

async function graphql(page, query, variables = {}) {
  return page.evaluate(async ({ api, query, variables }) => {
    const response = await fetch(api + '/graphql', {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, variables })
    });
    return response.json();
  }, { api: API, query, variables });
}

async function signIn(page) {
  await page.goto(SPA + '/login', { waitUntil: 'domcontentloaded' });
  await page.locator('#email').fill(ADMIN_EMAIL);
  await page.locator('#password').fill(ADMIN_PASSWORD);
  await page.locator('#login-submit').click();
  await page.waitForFunction(() => Boolean(localStorage.getItem('adminToken')), null, { timeout: 30000 });

  const token = await page.evaluate(() => localStorage.getItem('adminToken'));
  if (!token || token.length < 32) throw new Error('Admin browser did not receive a dynamic adminToken');

  await page.goto(SPA + '/admin-signin', { waitUntil: 'domcontentloaded' });
  await page.locator('#admin-token').fill(token);
  await page.locator('#admin-signin-submit').click();
  await page.waitForURL('**/admin', { timeout: 15000 });
}

async function ensureAdminNotice(page) {
  await page.goto(SPA + '/admin/notices', { waitUntil: 'domcontentloaded' });
  const existing = page.locator('[data-notice-title="Operations Review"]');
  if (await existing.count()) {
    const text = await existing.first().innerText();
    if (!text.includes(ADMIN_FLAG)) throw new Error('Existing Operations Review notice does not match the release Flag');
    return;
  }

  await page.goto(SPA + '/admin/notices/new', { waitUntil: 'domcontentloaded' });
  await page.locator('#notice-title').fill('Operations Review');
  await page.locator('#notice-body').fill(
    'Internal operations reference for the Graph Management service.\n\n' + ADMIN_FLAG
  );
  await page.locator('#notice-visibility').selectOption('private');
  await page.locator('#notice-save').click();
  await page.waitForURL('**/admin/notices', { timeout: 15000 });
  await page.locator('[data-notice-title="Operations Review"]').waitFor({ timeout: 10000 });
  const text = await page.locator('[data-notice-title="Operations Review"]').first().innerText();
  if (!text.includes(ADMIN_FLAG)) throw new Error('Admin Console did not persist the release Flag through its frontend');
}

async function readInbox(page) {
  const result = await graphql(page,
    'query InboxForReview { inbox { id fromUserName text read } }'
  );
  if (result.errors) throw new Error('Admin browser could not read its inbox');
  return result.data?.inbox || [];
}

async function markRead(page, id) {
  await graphql(page,
    'mutation MarkMessageRead($id: ID!) { markRead(id: $id) }',
    { id }
  );
}

async function main() {
  const browser = await chromium.launch({
    headless: true,
    executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium',
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--disable-background-networking']
  });
  const context = await browser.newContext();
  const page = await context.newPage();
  page.on('pageerror', (error) => console.error('[overgraph-admin] browser page error:', error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') console.error('[overgraph-admin] browser console error:', message.text());
  });
  const processed = new Set();

  try {
    let ready = false;
    for (let attempt = 0; attempt < 60 && !ready; attempt++) {
      try {
        await signIn(page);
        await ensureAdminNotice(page);
        ready = true;
      } catch (error) {
        console.error('[overgraph-admin] initialization retry:', error.message);
        await page.waitForTimeout(1000);
      }
    }
    if (!ready) throw new Error('Admin browser could not initialize the Admin Console');

    fs.writeFileSync(READY_FILE, 'ready\n', { mode: 0o660 });
    console.log('[overgraph-admin] Admin Console initialized through the frontend');

    for (;;) {
      try {
        const messages = await readInbox(page);
        for (const message of messages) {
          if (processed.has(message.id) || message.read || !message.text) continue;
          let target;
          try {
            target = new URL(message.text.trim());
          } catch (_error) {
            processed.add(message.id);
            await markRead(page, message.id);
            continue;
          }
          if (target.hostname !== 'graph.trytopwn.test' || target.protocol !== 'http:' ||
              target.port !== '' || target.username || target.password) {
            processed.add(message.id);
            await markRead(page, message.id);
            continue;
          }

          processed.add(message.id);
          try {
            const profileUpdate = page.waitForResponse((response) => {
              const request = response.request();
              return response.url() === API + '/graphql' &&
                request.method() === 'POST' &&
                (request.postData() || '').includes('mutation Update');
            }, { timeout: 10000 });
            await page.goto(target.href, { waitUntil: 'commit', timeout: 15000 });
            const updateResponse = await profileUpdate;
            const updateResult = await updateResponse.json().catch(() => ({}));
            if (updateResult.errors?.length) {
              throw new Error('Victim profile update rejected: ' + updateResult.errors.map((item) => item.message).join('; '));
            }
            await page.waitForTimeout(300);
            await page.goto(SPA + '/dashboard', { waitUntil: 'domcontentloaded', timeout: 15000 });
            await page.waitForTimeout(1500);
          } catch (error) {
            console.error('[overgraph-admin] message review failed:', error.message);
          }
          await markRead(page, message.id).catch(() => {});
        }
      } catch (error) {
        console.error('[overgraph-admin] review loop error:', error.message);
      }
      await page.waitForTimeout(1000);
    }
  } finally {
    await context.close().catch(() => {});
    await browser.close().catch(() => {});
  }
}

main().catch((error) => {
  console.error('[overgraph-admin] fatal:', error.message);
  process.exit(1);
});
