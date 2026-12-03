'use strict';
const express = require('express');
const session = require('express-session');
const crypto = require('crypto');
const { promisify } = require('util');
const scrypt = promisify(crypto.scrypt);
const mysql = require('mysql2/promise');
const { WebSocketServer } = require('ws');
const http = require('http');

const app = express();
app.disable('x-powered-by');
app.use(express.urlencoded({ extended: false }));
// Real signed sessions for this isolated one-process supporter service.
const sessionMiddleware = session({
  name: 'soccer.sid',
  secret: crypto.randomBytes(32).toString('hex'),
  resave: false,
  saveUninitialized: false,
  cookie: { httpOnly: true, sameSite: 'lax', maxAge: 30 * 60 * 1000 }
});
app.use(sessionMiddleware);
app.use('/assets', express.static('/var/www/html/player/assets', {
  index: false,
  dotfiles: 'deny'
}));

const db = mysql.createPool({
  host: '127.0.0.1',
  user: 'ticket_reader',
  password: 'ticket_reader_pass',
  database: 'soccer_db',
  connectionLimit: 3
});
const supporterDb = mysql.createPool({
  host: '127.0.0.1',
  user: 'supporter_app',
  password: 'supporter_local_only_2022',
  database: 'soccer_db',
  connectionLimit: 2
});

async function hashPassword(password) {
  const salt = crypto.randomBytes(16).toString('hex');
  const hash = await scrypt(password, salt, 64);
  return salt + ':' + hash.toString('hex');
}

async function verifyPassword(password, stored) {
  const [salt, hex] = String(stored).split(':');
  if (!/^[0-9a-f]{32}$/.test(salt || '') || !/^[0-9a-f]{128}$/.test(hex || '')) return false;
  const expected = Buffer.from(hex, 'hex');
  const candidate = await scrypt(password, salt, expected.length);
  return crypto.timingSafeEqual(candidate, expected);
}

// A new supporter receives one real, unique complimentary ticket in MariaDB.
async function createSupporter(username, password) {
  const passwordHash = await hashPassword(password);
  const connection = await supporterDb.getConnection();
  try {
    await connection.beginTransaction();
    let ticketId;
    for (let attempt = 0; attempt < 8; attempt += 1) {
      const candidate = crypto.randomInt(100000, 1000000);
      try {
        await connection.execute(
          'INSERT INTO tickets (id,event_name) VALUES (?,?)',
          [candidate, 'City Cup Final']
        );
        ticketId = candidate;
        break;
      } catch (error) {
        if (error.code !== 'ER_DUP_ENTRY') throw error;
      }
    }
    if (ticketId === undefined) throw new Error('Could not allocate a ticket');
    await connection.execute(
      'INSERT INTO supporters (username,password_hash,ticket_id) VALUES (?,?,?)',
      [username, passwordHash, ticketId]
    );
    await connection.commit();
    return ticketId;
  } catch (error) {
    await connection.rollback();
    throw error;
  } finally {
    connection.release();
  }
}

function signIn(req, res, username) {
  req.session.regenerate((error) => {
    if (error) return res.status(503).send('Session unavailable');
    req.session.username = username;
    req.session.save((saveError) => {
      if (saveError) return res.status(503).send('Session unavailable');
      res.redirect('/check');
    });
  });
}

function requireSupporter(req, res, next) {
  if (!req.session || !req.session.username) return res.redirect('/login');
  next();
}

function requireApiSupporter(req, res, next) {
  if (!req.session || !req.session.username) {
    return res.status(401).json({ error: 'Sign in required' });
  }
  next();
}

app.get('/healthz', async (_req, res) => {
  try {
    await Promise.all([
      db.query('SELECT 1'),
      supporterDb.query('SELECT 1'),
      db.query('SELECT COUNT(*) FROM matches')
    ]);
    res.send('ok');
  } catch (_) {
    res.status(503).send('db unavailable');
  }
});

app.get('/', (_req, res) => res.sendFile('/var/www/html/player/index.html'));
app.get('/matches', (_req, res) => res.sendFile('/var/www/html/player/matches.html'));
app.get('/register', (_req, res) => res.sendFile('/var/www/html/player/register.html'));
app.get('/login', (_req, res) => res.sendFile('/var/www/html/player/login.html'));
app.get('/check', requireSupporter, (_req, res) => res.sendFile('/var/www/html/player/check.html'));

app.get('/api/matches', async (_req, res) => {
  try {
    const [rows] = await db.execute(
      'SELECT id,home_team,away_team,home_score,away_score,match_date,venue,status FROM matches ORDER BY match_date DESC'
    );
    res.json(rows);
  } catch (_) {
    res.status(503).json({ error: 'Match service unavailable' });
  }
});

app.get('/api/me', requireApiSupporter, async (req, res) => {
  try {
    const [rows] = await supporterDb.execute(
      'SELECT username,ticket_id FROM supporters WHERE username = ?',
      [req.session.username]
    );
    if (rows.length !== 1) return res.status(404).json({ error: 'Supporter account not found' });
    res.json({ username: rows[0].username, ticket_id: rows[0].ticket_id });
  } catch (_) {
    res.status(503).json({ error: 'Supporter service unavailable' });
  }
});

app.post('/register', async (req, res) => {
  const username = String(req.body.username || '').trim().toLowerCase();
  const password = String(req.body.password || '');
  if (!/^[a-z0-9_]{3,20}$/.test(username) || password.length < 8 || password.length > 128) {
    return res.status(422).send('Choose a 3-20 character username and password of at least 8 characters.');
  }
  try {
    await createSupporter(username, password);
    signIn(req, res, username);
  } catch (error) {
    if (error.code === 'ER_DUP_ENTRY') return res.status(409).send('Username already registered. Sign in instead.');
    res.status(503).send('Registration service unavailable.');
  }
});

app.post('/login', async (req, res) => {
  const username = String(req.body.username || '').trim().toLowerCase();
  const password = String(req.body.password || '');
  if (!/^[a-z0-9_]{3,20}$/.test(username) || password.length > 128) {
    return res.status(401).send('Invalid username or password.');
  }
  try {
    const [rows] = await supporterDb.execute(
      'SELECT username,password_hash FROM supporters WHERE username = ?',
      [username]
    );
    if (rows.length !== 1 || !(await verifyPassword(password, rows[0].password_hash))) {
      return res.status(401).send('Invalid username or password.');
    }
    signIn(req, res, username);
  } catch (_) {
    res.status(503).send('Login service unavailable.');
  }
});

app.post('/logout', (req, res) => {
  req.session.destroy(() => {
    res.clearCookie('soccer.sid', { path: '/' });
    res.redirect('/login');
  });
});

const httpServer = http.createServer(app);
httpServer.listen(3000, '127.0.0.1');

// The ticket office and WebSocket use the same signed supporter session.
const wsServer = new WebSocketServer({ noServer: true, maxPayload: 4096 });
const wsHttpServer = http.createServer();
wsHttpServer.on('upgrade', (request, socket, head) => {
  sessionMiddleware(request, {}, (error) => {
    if (error || !request.session || !request.session.username) {
      socket.write('HTTP/1.1 401 Unauthorized\r\nConnection: close\r\n\r\n');
      socket.destroy();
      return;
    }
    wsServer.handleUpgrade(request, socket, head, (ws) => wsServer.emit('connection', ws, request));
  });
});
wsHttpServer.listen(9091, '0.0.0.0');

wsServer.on('connection', (socket) => {
  socket.on('message', async (packet) => {
    try {
      const payload = JSON.parse(packet.toString());
      if (!payload || (typeof payload.id !== 'string' && typeof payload.id !== 'number')) {
        return socket.send('Invalid ticket');
      }
      // Intentional original Soccer-style vulnerability: actual SQL interpolation into MariaDB.
      const [rows] = await db.query(`SELECT id FROM tickets WHERE id = ${payload.id}`);
      socket.send(rows.length > 0 ? 'Ticket Exists' : "Ticket Doesn't Exist");
    } catch (_) {
      socket.send('Ticket lookup failed');
    }
  });
});

process.on('SIGTERM', () => {
  wsServer.close();
  wsHttpServer.close();
  httpServer.close();
  db.end();
  supporterDb.end();
});
