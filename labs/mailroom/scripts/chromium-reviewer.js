const { MongoClient } = require('mongodb');
const { chromium } = require('playwright-core');

const client = new MongoClient('mongodb://127.0.0.1:27017');
const REVIEW_INTERVAL_MS = 4000;
const REVIEW_WAIT_MS = 30000;
const STALE_REVIEW_MS = 120000;

async function main() {
  await client.connect();
  const inquiries = client.db('mailroom').collection('inquiries');
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium',
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu']
  });

  async function reviewOnce() {
    const staleBefore = new Date(Date.now() - STALE_REVIEW_MS);
    const claimable = {
      reviewed: false,
      $or: [
        { reviewing: { $ne: true } },
        { reviewStartedAt: { $lt: staleBefore } }
      ]
    };
    const pending = await inquiries.find(claimable).sort({ createdAt: 1 }).limit(3).toArray();

    for (const item of pending) {
      const claim = await inquiries.updateOne(
        { _id: item._id, ...claimable },
        { $set: { reviewing: true, reviewStartedAt: new Date() } }
      );
      if (claim.modifiedCount !== 1) continue;

      const context = await browser.newContext({ viewport: { width: 1365, height: 900 } });
      let visited = false;
      try {
        const page = await context.newPage();
        await page.goto('http://mailroom.ttp/inquiries/' + item._id + '.html', {
          waitUntil: 'load',
          timeout: 20000
        });
        await page.waitForTimeout(REVIEW_WAIT_MS);
        visited = true;
      } catch (error) {
        process.stderr.write('Chromium reviewer visit failed: ' + error.message + '\n');
      } finally {
        await context.close();
        if (visited) {
          await inquiries.updateOne(
            { _id: item._id },
            { $set: { reviewed: true, reviewedAt: new Date() }, $unset: { reviewing: '' } }
          );
        } else {
          await inquiries.updateOne(
            { _id: item._id },
            {
              $unset: { reviewing: '' },
              $set: { lastReviewErrorAt: new Date() }
            }
          );
        }
      }
    }
  }

  process.stdout.write('Mailroom Chromium reviewer started\n');
  await reviewOnce();
  setInterval(() => reviewOnce().catch(error => {
    process.stderr.write('Reviewer loop error: ' + error.message + '\n');
  }), REVIEW_INTERVAL_MS);
}

main().catch(error => {
  process.stderr.write('Chromium reviewer startup failed: ' + error.stack + '\n');
  process.exit(1);
});
