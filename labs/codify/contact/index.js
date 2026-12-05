'use strict';

// Reconstructed filesystem artifact. The original Contact application was not
// running on Codify and was not configured in Apache or PM2.
const express = require('express');
const sqlite3 = require('sqlite3').verbose();
const bcrypt = require('bcryptjs');
const session = require('express-session');

const app = express();
const port = 3001;
const db = new sqlite3.Database('tickets.db');

db.serialize(() => {
  db.run('CREATE TABLE IF NOT EXISTS tickets (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, topic TEXT, description TEXT, status TEXT)');
  db.run('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT)');
});

app.use(session({
  secret: 'G3U9SHG29S872HA028DH278D9178D90A782GH',
  resave: false,
  saveUninitialized: true
}));

app.get('/', (req, res) => {
  if (req.session.userId) return res.redirect('/tickets');
  return res.redirect('/login');
});
app.get('/login', (_req, res) => res.sendFile(__dirname + '/templates/login.html'));
app.get('/tickets', (req, res) => {
  if (!req.session.userId) return res.sendStatus(401);
  return res.sendFile(__dirname + '/templates/tickets.html');
});
app.get('/submit_ticket', (_req, res) => res.sendFile(__dirname + '/templates/ticket.html'));

app.post('/login', (req, res) => {
  let data = '';
  req.on('data', chunk => { data += chunk; });
  req.on('end', () => {
    const formData = new URLSearchParams(data);
    const username = formData.get('username');
    const password = formData.get('password');
    db.get('SELECT id, username, password FROM users WHERE username = ?', [username], (err, row) => {
      if (err) return res.sendStatus(500);
      if (!row) return res.sendStatus(401);
      bcrypt.compare(password, row.password, (compareError, result) => {
        if (compareError) return res.sendStatus(500);
        if (!result) return res.sendStatus(401);
        req.session.userId = row.id;
        return res.redirect('/tickets');
      });
    });
  });
});

app.post('/submit_ticket', (req, res) => {
  let data = '';
  req.on('data', chunk => { data += chunk; });
  req.on('end', () => {
    const formData = new URLSearchParams(data);
    const name = formData.get('name');
    const topic = formData.get('topic');
    const description = formData.get('description');
    const statement = db.prepare('INSERT INTO tickets (name, topic, description, status) VALUES (?, ?, ?, ?)');
    statement.run(name, topic, description, 'open', err => {
      if (err) return res.sendStatus(500);
      return res.send('Ticket created successfully.');
    });
  });
});

app.get('/api/tickets', (req, res) => {
  if (!req.session.userId) return res.sendStatus(401);
  db.all('SELECT id, name, topic, description, status FROM tickets', (err, rows) => {
    if (err) return res.sendStatus(500);
    return res.send(rows);
  });
});
app.post('/logout', (req, res) => {
  delete req.session.userId;
  return res.redirect('/');
});
app.listen(port, () => process.stdout.write('Contact migration application listening on port ' + port + '\n'));
