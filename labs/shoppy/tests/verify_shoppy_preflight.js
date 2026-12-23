const assert = require('node:assert/strict');
const fs = require('node:fs');
const { chromium } = require('playwright');

const baseUrl = (process.env.SHOPPY_URL || 'http://127.0.0.1:18080').replace(/\/$/, '');

async function downloadExport(page) {
  const downloadPromise = page.waitForEvent('download');
  await page.getByRole('link', { name: /Download export/ }).click();
  const download = await downloadPromise;
  const filePath = await download.path();
  assert.ok(filePath, 'browser did not produce an export download');
  return JSON.parse(fs.readFileSync(filePath, 'utf8'));
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    fs.mkdirSync('artifacts', { recursive: true });
    const publicContext = await browser.newContext();
    const publicPage = await publicContext.newPage();
    await publicPage.goto(baseUrl + '/');
    assert.equal(await publicPage.title(), 'Shoppy Wait Page');
    assert.equal(await publicPage.evaluate(() => window.jQuery.fn.jquery), '1.10.2');
    assert.equal(await publicPage.evaluate(() => typeof window.jQuery.fn.parallax), 'function');
    assert.equal(await publicPage.evaluate(() => typeof window.jQuery.fn.countdown), 'function');
    assert.equal(await publicPage.evaluate(() => Boolean(window.jQuery('#scene').data('api'))), true);
    assert.equal(await publicPage.locator('#scene > .layer').count(), 4);
    const backgroundResponse = await publicPage.request.get(baseUrl + '/images/background.jpg');
    assert.equal(backgroundResponse.status(), 200);
    assert.ok((await publicPage.locator('.background').evaluate((el) => getComputedStyle(el).backgroundImage)).includes('background.jpg'));
    await publicPage.locator('#countdown > div').first().waitFor();
    await publicPage.locator('.preloader').waitFor({ state: 'hidden' });
    assert.equal(await publicPage.locator('#countdown > div').count(), 4);
    assert.equal(await publicPage.getByText('Shoppy beta coming soon ! Stay tuned for beta access !').count(), 1);
    assert.equal(await publicPage.locator('form').count(), 0);
    await publicPage.screenshot({ path: 'artifacts/shoppy-home.png', fullPage: true });
    await publicContext.close();

    const anonymous = await browser.newContext();
    const anonymousResponse = await anonymous.request.get(baseUrl + '/exports/export-search.json', { maxRedirects: 0 });
    assert.equal(anonymousResponse.status(), 302, 'anonymous export request should redirect to login');
    assert.match(anonymousResponse.headers().location || '', /\/login$/);
    const legacyResponse = await anonymous.request.get(baseUrl + '/admin/search-users/export', { maxRedirects: 0 });
    assert.equal(legacyResponse.status(), 404, 'non-original export route should not exist');
    await anonymous.close();

    const normalContext = await browser.newContext({ acceptDownloads: true });
    const normalPage = await normalContext.newPage();
    await normalPage.goto(baseUrl + '/login');
    await normalPage.screenshot({ path: 'artifacts/shoppy-login.png', fullPage: true });
    await normalPage.getByLabel('Username').fill('josh');
    await normalPage.getByLabel('Password').fill('remembermethisway');
    await normalPage.getByRole('button', { name: 'Log In' }).click();
    await normalPage.waitForURL('**/admin');
    await normalPage.getByRole('heading', { name: 'Products of Shoppy App' }).waitFor();
    await normalPage.screenshot({ path: 'artifacts/shoppy-admin.png', fullPage: true });
    for (const product of ['PC', 'Smartphone', 'Backpack', 'Jacket', 'Ventilator', 'Controller']) {
      await normalPage.getByRole('row').filter({ hasText: product }).waitFor();
    }
    await normalPage.getByRole('link', { name: /Search for users/ }).click();
    await normalPage.getByLabel('Username').fill('admin');
    await normalPage.getByLabel('Username').press('Enter');
    await normalPage.getByRole('link', { name: /Download export/ }).waitFor();
    assert.equal(new URL(await normalPage.getByRole('link', { name: /Download export/ }).getAttribute('href'), baseUrl).pathname, '/exports/export-search.json');
    await normalPage.screenshot({ path: 'artifacts/shoppy-search.png', fullPage: true });
    const records = await downloadExport(normalPage);
    assert.equal(records.length, 1);
    assert.equal(records[0].username, 'admin');
    assert.equal(records[0]._id, '62db0e93d6d6a999a66ee67a');
    assert.equal(records[0].password, '23c6877d9e2b564ef8b32c3a23de27b2');
    assert.ok(!JSON.stringify(records).includes('TTP{'), 'normal user export must not expose the training Flag');
    await normalContext.close();

    process.stdout.write('ALL_SHOPPY_BROWSER_PREFLIGHT_TESTS_PASSED\n');
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
