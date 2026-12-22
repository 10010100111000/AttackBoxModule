const { MongoClient } = require('mongodb');
const { JSDOM } = require('jsdom');

const MONGO_URI = process.env.MONGO_URI || 'mongodb://127.0.0.1:27017';
const REVIEW_INTERVAL_MS = 10000;

async function reviewOnce() {
  const client = new MongoClient(MONGO_URI);
  try {
    await client.connect();
    const db = client.db('mailroom');
    const inquiries = db.collection('inquiries');
    const pending = await inquiries.find({ reviewed: false }).limit(5).toArray();

    for (const item of pending) {
      try {
        const dom = new JSDOM(`<!DOCTYPE html><body>${item.message}</body>`, {
          url: 'http://127.0.0.1:3000/admin/inquiries',
          runScripts: 'dangerously',
          resources: 'usable',
          beforeParse(window) {
            window.fetch = global.fetch;
          }
        });
        await new Promise((r) => setTimeout(r, 500));
        dom.window.close();
      } catch (err) {
        console.error('Reviewer DOM error:', err.message);
      }
      await inquiries.updateOne({ _id: item._id }, { $set: { reviewed: true } });
    }
  } finally {
    await client.close();
  }
}

setInterval(() => {
  reviewOnce().catch((err) => console.error('Reviewer loop error:', err.message));
}, REVIEW_INTERVAL_MS);

console.log('Mailroom admin reviewer bot started.');
