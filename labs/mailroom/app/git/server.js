const express = require('express');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = process.env.GIT_PORT || 3002;

app.get('/health', (req, res) => {
  res.json({ status: 'ok', service: 'mailroom-git' });
});

app.get('/', (req, res) => {
  res.send(`<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><title>Mailroom Git</title>
<style>body{font-family:system-ui,sans-serif;margin:0;background:#f8fafc;color:#0f172a}header{background:#0f172a;color:#fff;padding:1rem 2rem}main{max-width:860px;margin:2rem auto;padding:0 1rem}.card{background:#fff;padding:1.25rem;border-radius:8px;border:1px solid #e2e8f0;margin-bottom:1rem}</style>
</head>
<body>
<header><strong>Mailroom Git</strong></header>
<main>
  <div class="card">
    <h2>Repositories</h2>
    <ul>
      <li><a href="/mailroom/staff-portal">mailroom/staff-portal</a> — Internal staff diagnostics portal</li>
      <li><a href="/mailroom/public-site">mailroom/public-site</a> — Corporate website</li>
    </ul>
  </div>
</main>
</body>
</html>`);
});

app.get('/mailroom/staff-portal', (req, res) => {
  const staffSrc = fs.readFileSync(path.join(__dirname, '../staff/server.js'), 'utf8');
  res.send(`<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><title>mailroom/staff-portal</title>
<style>body{font-family:system-ui,sans-serif;margin:0;background:#f8fafc}header{background:#0f172a;color:#fff;padding:1rem 2rem}main{max-width:960px;margin:2rem auto;padding:0 1rem}pre{background:#1e293b;color:#e2e8f0;padding:1rem;border-radius:8px;overflow-x:auto}</style>
</head>
<body>
<header><a href="/" style="color:#94a3b8;text-decoration:none">Mailroom Git</a> / <strong>mailroom/staff-portal</strong></header>
<main>
  <h3>server.js</h3>
  <pre>${staffSrc.replace(/</g, '&lt;')}</pre>
</main>
</body>
</html>`);
});

app.get('/mailroom/public-site', (req, res) => {
  res.send('<html><body><h2>mailroom/public-site</h2><p>Corporate landing page repository.</p><a href="/">Back</a></body></html>');
});

app.listen(PORT, '127.0.0.1', () => {
  console.log(`Mailroom git app listening on 127.0.0.1:${PORT}`);
});
