const express = require('express');
const session = require('express-session');
const { MongoClient } = require('mongodb');
const { exec } = require('child_process');

const app = express();
const PORT = process.env.STAFF_PORT || 3001;
const MONGO_URI = process.env.MONGO_URI || 'mongodb://127.0.0.1:27017';

app.use(express.urlencoded({ extended: true }));
app.use(express.json());
app.use(session({
  secret: process.env.SESSION_SECRET || 'mailroom-staff-session-key',
  resave: false,
  saveUninitialized: false,
  cookie: { httpOnly: true }
}));

let db;
async function getDb() {
  if (!db) {
    const client = new MongoClient(MONGO_URI);
    await client.connect();
    db = client.db('mailroom');
  }
  return db;
}

function page(title, body) {
  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>${title} - Mailroom Staff</title>
  <style>
    body { font-family: system-ui, sans-serif; margin: 0; background: #f3f4f6; color: #111827; }
    nav { background: #1e293b; color: #fff; padding: 1rem 2rem; display: flex; justify-content: space-between; }
    nav a { color: #cbd5e1; text-decoration: none; margin-left: 1rem; }
    main { max-width: 820px; margin: 2rem auto; padding: 0 1rem; }
    .card { background: #fff; padding: 1.5rem; border-radius: 8px; box-shadow: 0 1px 2px rgba(0,0,0,0.06); margin-bottom: 1rem; }
    input, button { padding: 0.6rem; margin-top: 0.4rem; border-radius: 6px; border: 1px solid #d1d5db; }
    input { width: 100%; box-sizing: border-box; margin-bottom: 1rem; }
    button { background: #0f172a; color: #fff; border: none; cursor: pointer; padding: 0.65rem 1.2rem; }
    pre { background: #0f172a; color: #e2e8f0; padding: 1rem; border-radius: 6px; overflow-x: auto; }
  </style>
</head>
<body>
  <nav>
    <strong>Mailroom Staff Portal</strong>
    <div><a href="/dashboard">Dashboard</a><a href="/inspect">Inspect</a><a href="/login">Login</a></div>
  </nav>
  <main>${body}</main>
</body>
</html>`;
}

app.get('/health', async (req, res) => {
  try {
    const database = await getDb();
    await database.command({ ping: 1 });
    res.json({ status: 'ok', service: 'mailroom-staff' });
  } catch (err) {
    res.status(500).json({ status: 'error', error: err.message });
  }
});

app.get('/', (req, res) => {
  res.redirect('/login');
});

app.get('/login', (req, res) => {
  const err = req.query.error ? '<p style="color:#dc2626;">Invalid credentials</p>' : '';
  res.send(page('Login', `
    <div class="card">
      <h2>Staff Sign In</h2>
      ${err}
      <form method="POST" action="/login">
        <label>Email</label>
        <input type="text" name="email" required placeholder="user@mailroom.htb">
        <label>Password</label>
        <input type="password" name="password" required>
        <button type="submit">Sign In</button>
      </form>
    </div>
  `));
});

app.post('/login', async (req, res) => {
  const { email, password } = req.body;
  const database = await getDb();
  const user = await database.collection('users').findOne({ email, password });
  if (!user) {
    return res.redirect('/login?error=1');
  }
  req.session.user = { email: user.email, role: user.role, username: user.username };
  res.redirect('/dashboard');
});

app.get('/dashboard', (req, res) => {
  if (!req.session.user) {
    res.status(302).set('Location', '/login');
  }
  res.send(page('Dashboard', `
    <div class="card">
      <h2>Staff Dashboard</h2>
      <p>Signed in as: <strong>${req.session.user ? req.session.user.email : 'guest'}</strong></p>
      <p>Internal tools: <a href="/inspect">Mail Header &amp; Host Inspector</a></p>
    </div>
  `));
});

app.post('/api/lookup', async (req, res) => {
  const database = await getDb();
  const { email, password } = req.body || {};
  const user = await database.collection('users').findOne({ email, password });
  if (!user) {
    return res.status(404).json({ found: false });
  }
  res.json({ found: true, username: user.username, role: user.role });
});

app.get('/inspect', (req, res) => {
  if (!req.session.user) {
    return res.redirect('/login');
  }
  res.send(page('Inspect', `
    <div class="card">
      <h2>Mail Host Inspector</h2>
      <form method="POST" action="/inspect">
        <label>Target Hostname</label>
        <input type="text" name="host" required placeholder="mailroom.htb">
        <button type="submit">Run Check</button>
      </form>
    </div>
  `));
});

app.post('/inspect', (req, res) => {
  if (!req.session.user) {
    return res.status(401).send('Unauthorized');
  }
  const host = String(req.body.host || '');
  if (/[;|& ]/.test(host)) {
    return res.status(400).send(page('Inspect', '<div class="card"><p style="color:#dc2626;">Blocked characters in host.</p></div>'));
  }
  exec(`ping -c 1 ${host}`, { timeout: 5000 }, (err, stdout, stderr) => {
    const out = stdout || stderr || (err ? err.message : '');
    res.send(page('Inspect', `
      <div class="card">
        <h2>Inspection Result</h2>
        <pre>${out.replace(/</g, '&lt;')}</pre>
        <a href="/inspect">Back</a>
      </div>
    `));
  });
});

app.listen(PORT, '127.0.0.1', () => {
  console.log(`Mailroom staff app listening on 127.0.0.1:${PORT}`);
});
