const assert = require('node:assert/strict');
const { chromium } = require('playwright');

(async () => {
  const base = process.env.FLINK_URL || 'http://127.0.0.1:18081';
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  try {
    await page.goto(base + '/', { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.getByText('Submit New Job', { exact: false }).first().waitFor({ state: 'visible', timeout: 30000 });
    const text = await page.locator('body').innerText();
    assert.match(text, /Flink/i);
    assert.match(text, /2\.0\.0/);
    assert.match(text, /Job\\s*Manager/i);
    assert.match(text, /Task\\s*Managers?/i);
    await page.screenshot({ path: 'artifacts/flink-dashboard.png', fullPage: true });
    await page.getByText('Submit New Job', { exact: false }).first().click();
    await page.locator('input[type="file"]').first().waitFor({ state: 'attached', timeout: 15000 });
    await page.screenshot({ path: 'artifacts/flink-submit-job.png', fullPage: true });
    console.log('PASS: native Flink dashboard and JAR submission view render in Chromium');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exit(1); });
