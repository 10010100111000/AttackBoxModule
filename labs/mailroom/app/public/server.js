const express = require('express');
const { MongoClient } = require('mongodb');

const app = express();
const PORT = process.env.PUBLIC_PORT || 3000;
const MONGO_URI = process.env.MONGO_URI || 'mongodb://127.0.0.1:27017';
const ADMIN_TOKEN = process.env.ADMIN_REVIEW_TOKEN || 'mailroom-internal-reviewer-2023';

app.use(express.urlencoded({ extended: true }));
app.use(express.json());

let db;
async function getDb() {
  if (!db) {
    const client = new MongoClient(MONGO_URI);
    await client.connect();
    db = client.db('mailroom');
  }
  return db;
}

function layout(title, body) {
  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${title} - Mailroom</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; margin: 0; background: #f5f7fa; color: #1f2937; }
    header { background: #111827; color: #fff; padding: 1rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    header a { color: #e5e7eb; text-decoration: none; margin-left: 1.25rem; font-size: 0.95rem; }
    header a:hover { color: #fff; }
    main { max-width: 960px; margin: 2rem auto; padding: 0 1.5rem; }
    .card { background: #fff; border-radius: 8px; padding: 1.5rem; box-shadow: 0 1px 3px rgba(0,0,0,0.08); margin-bottom: 1.5rem; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; }
    input, textarea { width: 100%; padding: 0.6rem; margin: 0.4rem 0 1rem; border: 1px solid #d1d5db; border-radius: 6px; box-sizing: border-box; }
    button { background: #2563eb; color: #fff; border: none; padding: 0.65rem 1.25rem; border-radius: 6px; cursor: pointer; font-weight: 600; }
    button:hover { background: #1d4ed8; }
    .muted { color: #6b7280; font-size: 0.9rem; }
    footer { text-align: center; padding: 2rem; color: #6b7280; font-size: 0.85rem; }
  </style>
</head>
<body>
  <header>
    <div><strong>Mailroom</strong> <span class="muted">Enterprise Relay</span></div>
    <nav>
      <a href="/">Home</a>
      <a href="/services">Services</a>
      <a href="/about">Team</a>
      <a href="/status">Status</a>
      <a href="/contact">Contact</a>
    </nav>
  </header>
  <main>${body}</main>
  <footer>&copy; 2023 Mailroom Communications Ltd. Internal portals: staff.mailroom.htb | git.mailroom.htb</footer>
</body>
</html>`;
}

app.get('/health', async (req, res) => {
  try {
    const database = await getDb();
    await database.command({ ping: 1 });
    res.json({ status: 'ok', service: 'mailroom-public' });
  } catch (err) {
    res.status(500).json({ status: 'error', error: err.message });
  }
});

app.get('/', (req, res) => {
  res.send(layout('Home', `
    <div class="card">
      <h1>Reliable Enterprise Mail Routing</h1>
      <p>Mailroom provides high-throughput SMTP relay, spam filtering, and internal correspondence archiving for distributed teams.</p>
    </div>
    <div class="grid">
      <div class="card">
        <h3>SMTP Relay</h3>
        <p class="muted">Dedicated outbound queues with DKIM/SPF signing and real-time delivery telemetry.</p>
      </div>
      <div class="card">
        <h3>Header Inspection</h3>
        <p class="muted">Automated diagnostics for staff to verify MX records and mail routing paths.</p>
      </div>
      <div class="card">
        <h3>24/7 Operations</h3>
        <p class="muted">Our engineering team reviews all external inquiries daily.</p>
      </div>
    </div>
  `));
});

app.get('/services', (req, res) => {
  res.send(layout('Services', `
    <div class="card">
      <h2>Managed Mail Services</h2>
      <ul>
        <li><strong>Inbound Filtering:</strong> Quarantine suspicious attachments and spoofing attempts.</li>
        <li><strong>Internal Archiving:</strong> Encrypted long-term storage for compliance.</li>
        <li><strong>Staff Portal:</strong> Internal diagnostics available to authorized staff on <code>staff.mailroom.htb</code>.</li>
      </ul>
    </div>
  `));
});

app.get('/about', (req, res) => {
  res.send(layout('Team', `
    <div class="card">
      <h2>Engineering &amp; Operations</h2>
      <div class="grid">
        <div><strong>Tristan</strong><p class="muted">Lead Systems Administrator &amp; Security Reviewer</p></div>
        <div><strong>Matthew</strong><p class="muted">Backend &amp; Mail Infrastructure Engineer</p></div>
        <div><strong>Elena</strong><p class="muted">Customer Operations</p></div>
      </div>
    </div>
  `));
});

app.get('/status', (req, res) => {
  res.send(layout('Status', `
    <div class="card">
      <h2>System Status</h2>
      <p>All mail relay nodes are operational. Average queue latency: 14ms.</p>
    </div>
  `));
});

app.get('/contact', (req, res) => {
  const sent = req.query.sent === '1';
  res.send(layout('Contact', `
    <div class="card">
      <h2>Contact Support</h2>
      ${sent ? '<p style="color:#059669;font-weight:600;">Your inquiry has been queued for review by our operations team.</p>' : ''}
      <form method="POST" action="/contact">
        <label>Name</label>
        <input type="text" name="name" required placeholder="Your name">
        <label>Email</label>
        <input type="email" name="email" required placeholder="you@example.com">
        <label>Message</label>
        <textarea name="message" rows="5" required placeholder="How can we help?"></textarea>
        <button type="submit">Send Inquiry</button>
      </form>
    </div>
  `));
});

app.post('/contact', async (req, res) => {
  const { name, email, message } = req.body;
  if (!name || !email || !message) {
    return res.status(400).send('Missing required fields');
  }
  const database = await getDb();
  await database.collection('inquiries').insertOne({
    name: String(name),
    email: String(email),
    message: String(message),
    reviewed: false,
    createdAt: new Date()
  });
  res.redirect('/contact?sent=1');
});

// Internal admin review page (intentionally vulnerable to Stored XSS in message)
app.get('/admin/inquiries', async (req, res) => {
  const token = req.query.token || req.headers['x-admin-token'];
  if (token !== ADMIN_TOKEN) {
    return res.status(403).send('Forbidden');
  }
  const database = await getDb();
  const inquiries = await database.collection('inquiries').find({}).sort({ createdAt: -1 }).limit(20).toArray();
  const rows = inquiries.map(item => `
    <div class="card">
      <div><strong>From:</strong> ${item.name} (${item.email})</div>
      <div class="muted">${item.createdAt}</div>
      <hr>
      <div class="inquiry-body">${item.message}</div>
    </div>
  `).join('');
  res.send(layout('Admin Inquiries', `<h2>Pending Inquiries</h2>${rows}`));
});

app.listen(PORT, '127.0.0.1', () => {
  console.log(`Mailroom public app listening on 127.0.0.1:${PORT}`);
});
