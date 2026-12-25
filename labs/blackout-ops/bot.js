'use strict';

const puppeteer = require('puppeteer');
const INTERNAL_ORIGIN = process.env.BOT_APP_ORIGIN || 'http://127.0.0.1:1337';

async function visitReport(url, adminEmail, adminPassword) {
  const target = new URL(url);
  if (target.protocol !== 'http:' && target.protocol !== 'https:') {
    throw new Error('Administrator reviewer only accepts HTTP or HTTPS URLs');
  }

  const browser = await puppeteer.launch({
    headless: true,
    args: [
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--disable-background-networking',
      '--no-first-run',
      '--no-default-browser-check',
      '--proxy-server=http://127.0.0.1:9999',
      '--proxy-bypass-list=127.0.0.1;localhost'
    ]
  });

  try {
    const page = await browser.newPage();
    page.setDefaultNavigationTimeout(15000);
    page.on('pageerror', (error) => console.error('[blackout-ops-bot] page error:', error.message));

    await page.goto(INTERNAL_ORIGIN + '/', { waitUntil: 'domcontentloaded' });
    await page.locator('#email').fill(adminEmail);
    await page.locator('#password').fill(adminPassword);
    await page.locator('#login-submit').click();
    await page.waitForFunction(
      () => window.location.pathname === '/dashboard',
      { timeout: 15000 }
    );

    console.log('[blackout-ops-bot] reviewing evidence:', target.href);
    await page.goto(target.href, { waitUntil: 'domcontentloaded', timeout: 15000 });
    // The evidence payload navigates the admin page to /dashboard after its action.
    // Waiting for that second navigation is part of the original bot contract.
    await page.waitForNavigation({ waitUntil: 'domcontentloaded', timeout: 20000 });
    return true;
  } finally {
    await browser.close().catch(() => {});
  }
}

module.exports = { visitReport };
