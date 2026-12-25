import { ApolloServer } from '@apollo/server';
import { expressMiddleware } from '@as-integrations/express5';
import express from 'express';
import jwt from 'jsonwebtoken';
import fs from 'node:fs';
import path from 'node:path';
import { randomBytes } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { openDatabase, getPublicUser } from './database.js';
import { typeDefs, resolvers } from './schema.js';

function loadJwtSecret(options) {
  if (options.jwtSecret) return options.jwtSecret;
  const filename = options.jwtSecretFile || process.env.SPEEDNET_JWT_SECRET_FILE || '/data/jwt-secret';
  fs.mkdirSync(path.dirname(filename), { recursive: true });
  if (!fs.existsSync(filename)) {
    fs.writeFileSync(filename, randomBytes(32).toString('hex'), { mode: 0o600, flag: 'wx' });
  }
  const secret = fs.readFileSync(filename, 'utf8').trim();
  if (secret.length < 32) throw new Error('SpeedNet JWT secret is missing or too short');
  return secret;
}

function authenticatedUser(db, token, secret) {
  if (typeof token !== 'string' || !token.trim()) return null;
  try {
    const claims = jwt.verify(token.trim(), secret);
    const row = db.prepare('SELECT * FROM users WHERE id = ?').get(Number(claims.userId));
    return getPublicUser(row);
  } catch {
    return null;
  }
}

function createHttpRateLimit() {
  const windows = new Map();
  const windowMs = 7000;
  const maxRequests = 8;

  return (req, res, next) => {
    const now = Date.now();
    const key = req.ip || req.socket.remoteAddress || 'unknown';
    let bucket = windows.get(key);
    if (!bucket || now - bucket.startedAt >= windowMs) {
      bucket = { startedAt: now, count: 0 };
      windows.set(key, bucket);
    }

    if (bucket.count >= maxRequests) {
      const retrySeconds = Math.max(1, Math.ceil((windowMs - (now - bucket.startedAt)) / 1000));
      res.setHeader('Retry-After', String(retrySeconds));
      return res.status(429).json({ errors: [{ message: 'Too Many Requests' }] });
    }

    bucket.count += 1;
    if (windows.size > 4096) {
      for (const [address, value] of windows) {
        if (now - value.startedAt >= windowMs) windows.delete(address);
      }
    }
    next();
  };
}

function csvCell(value) {
  const text = String(value ?? '');
  return '"' + text.replace(/"/g, '""') + '"';
}

function formatMailDate(value) {
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit'
  }).format(new Date(value));
}

export async function createApp(options = {}) {
  const db = openDatabase({
    dbPath: options.dbPath,
    flagFile: options.flagFile,
    flagValue: options.flagValue
  });
  const secret = loadJwtSecret(options);
  const app = express();
  app.set('trust proxy', 'loopback');
  app.use((req, res, next) => {
    res.setHeader('Access-Control-Allow-Origin', '*');
    if (req.method === 'OPTIONS') {
      res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization');
      res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
      return res.status(204).end();
    }
    next();
  });
  app.use(express.json({ limit: '2mb' }));

  const apollo = new ApolloServer({
    typeDefs,
    resolvers,
    introspection: true,
    allowBatchedHttpRequests: true
  });
  await apollo.start();

  app.use('/graphql', createHttpRateLimit(), expressMiddleware(apollo, {
    context: async ({ req }) => ({
      db,
      secret,
      req,
      user: authenticatedUser(db, req.headers.authorization, secret)
    })
  }));

  app.get('/healthz', (_req, res) => {
    try {
      db.prepare('SELECT 1 AS ok').get();
      res.status(200).json({ status: 'ok', database: 'ok' });
    } catch {
      res.status(503).json({ status: 'error', database: 'unavailable' });
    }
  });

  app.get('/emails/api/messages', (_req, res) => {
    const rows = db.prepare(
      'SELECT id, to_email, from_email, subject, body, created_at FROM mail_messages ' +
      'WHERE to_email = ? COLLATE NOCASE ORDER BY id DESC LIMIT 100'
    ).all('test@email.htb');
    res.setHeader('Cache-Control', 'no-store');
    res.json({
      messages: rows.map((row) => ({
        id: String(row.id),
        from: row.from_email,
        to: row.to_email,
        subject: row.subject,
        body: row.body,
        date: formatMailDate(row.created_at)
      }))
    });
  });

  app.get('/api/invoices/:id/download', (req, res) => {
    const user = authenticatedUser(db, req.headers.authorization, secret);
    if (!user) return res.status(401).json({ error: 'Authentication required' });
    const invoiceId = Number(req.params.id);
    if (!Number.isSafeInteger(invoiceId) || invoiceId < 1) return res.status(404).end();
    const row = db.prepare(
      'SELECT id, invoice_number, invoice_date, amount, status FROM invoices WHERE id = ? AND user_id = ?'
    ).get(invoiceId, Number(user.id));
    if (!row) return res.status(404).end();

    const csv = [
      'Invoice Number,Date,Amount,Status',
      [
        csvCell(row.invoice_number),
        csvCell(row.invoice_date),
        csvCell(Number(row.amount).toFixed(2)),
        csvCell(row.status)
      ].join(',')
    ].join('\n') + '\n';
    res.setHeader('Content-Type', 'text/csv; charset=utf-8');
    res.setHeader('Content-Disposition', 'attachment; filename="invoice-' + row.id + '.csv"');
    res.setHeader('Cache-Control', 'no-store');
    res.send(csv);
  });

  const distDir = options.distDir || fileURLToPath(new URL('../dist', import.meta.url));
  const indexFile = path.join(distDir, 'index.html');
  if (fs.existsSync(distDir)) {
    app.use(express.static(distDir, { fallthrough: true, maxAge: '1h' }));
  }
  app.use((req, res) => {
    if (req.method === 'GET' && fs.existsSync(indexFile)) return res.sendFile(indexFile);
    return res.status(404).json({ error: 'Not found' });
  });

  return {
    app,
    db,
    apollo,
    close: async () => {
      await apollo.stop();
      db.close();
    }
  };
}
