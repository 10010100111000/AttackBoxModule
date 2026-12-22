const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const express = require('express');
const session = require('express-session');
const { MongoClient } = require('mongodb');

const PORT = Number(process.env.PORT || 3000);
const MONGO_URL = process.env.MONGO_URL || 'mongodb://127.0.0.1:27017/shoppy';
const DB_NAME = process.env.MONGO_DB || 'shoppy';
const SESSION_SECRET = process.env.SESSION_SECRET || crypto.randomBytes(32).toString('hex');
const PUBLIC_DIR = process.env.PUBLIC_DIR || path.join(__dirname, '..', 'public');
const EXPORTS_DIR = path.join(PUBLIC_DIR, 'exports');

fs.mkdirSync(EXPORTS_DIR, { recursive: true });

const app = express();
app.disable('x-powered-by');
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

app.use(express.urlencoded({ extended: false, limit: '32kb' }));
app.use(express.json({ limit: '32kb' }));
app.use(
  session({
    secret: SESSION_SECRET,
    resave: false,
    saveUninitialized: false,
    cookie: { httpOnly: true, sameSite: 'lax' },
  })
);
app.use(express.static(PUBLIC_DIR, { index: false }));

let db;

function md5(value) {
  return crypto.createHash('md5').update(String(value || '')).digest('hex');
}

function requireAuth(req, res, next) {
  if (!req.session || !req.session.user) {
    return res.redirect('/login');
  }
  return next();
}

app.get('/healthz', async (_req, res) => {
  try {
    await db.command({ ping: 1 });
    return res.json({ status: 'ok', mongodb: 'ok' });
  } catch (_err) {
    return res.status(503).json({ status: 'error' });
  }
});

app.get('/', (_req, res) => {
  return res.render('index');
});

app.get('/login', (req, res) => {
  if (req.session && req.session.user) {
    return res.redirect('/admin');
  }
  return res.render('login', { error: req.query.error || null });
});

app.post('/login', async (req, res) => {
  const { username, password } = req.body || {};
  if (typeof username !== 'string' || typeof password !== 'string' || !username) {
    return res.redirect('/login?error=WrongCredentials');
  }

  const passwordHash = md5(password);
  // Deliberately preserve the original Shoppy training flaw: user input is
  // concatenated into MongoDB's JavaScript $where expression.
  const whereExpr = `this.username == '${username}' && this.password == '${passwordHash}'`;

  try {
    const user = await db.collection('users').findOne(
      { $where: whereExpr },
      { maxTimeMS: 3000 }
    );
    if (!user) {
      return res.redirect('/login?error=WrongCredentials');
    }

    req.session.user = {
      id: String(user._id),
      username: user.username,
    };
    return res.redirect('/admin');
  } catch (_err) {
    return res.redirect('/login?error=WrongCredentials');
  }
});

app.post('/logout', (req, res) => {
  req.session.destroy(() => {
    res.clearCookie('connect.sid', { path: '/' });
    res.redirect('/login');
  });
});

app.get('/admin', requireAuth, async (req, res, next) => {
  try {
    const products = await db.collection('products').find({}).sort({ _id: 1 }).toArray();
    return res.render('admin', {
      user: req.session.user,
      products,
    });
  } catch (err) {
    return next(err);
  }
});

app.get('/admin/search-users', requireAuth, async (req, res) => {
  const queryUsername = typeof req.query.username === 'string' ? req.query.username : '';
  if (!queryUsername) {
    return res.render('search-users', {
      user: req.session.user,
      queryUsername: '',
      exportReady: false,
      error: null,
    });
  }

  // Deliberately preserve the original Shoppy training flaw in the user search.
  const whereExpr = `this.username == '${queryUsername}'`;
  try {
    const results = await db.collection('users').find(
      { $where: whereExpr },
      {
        maxTimeMS: 3000,
        projection: { _id: 1, username: 1, password: 1, notes: 1 },
      }
    ).toArray();

    if (results.length === 0) {
      return res.render('search-users', {
        user: req.session.user,
        queryUsername,
        exportReady: false,
        error: 'No matching user found.',
      });
    }

    const exportPath = path.join(EXPORTS_DIR, 'export-search.json');
    fs.writeFileSync(exportPath, JSON.stringify(results, null, 2), { encoding: 'utf8', mode: 0o644 });
    return res.render('search-users', {
      user: req.session.user,
      queryUsername,
      exportReady: true,
      error: null,
    });
  } catch (_err) {
    return res.render('search-users', {
      user: req.session.user,
      queryUsername,
      exportReady: false,
      error: 'Search query failed.',
    });
  }
});

app.use((req, res) => {
  return res.status(404).type('text/plain').send('Not Found');
});

app.use((err, _req, res, _next) => {
  if (err && err.type === 'entity.parse.failed') {
    return res.status(400).type('text/plain').send('Bad Request');
  }
  return res.status(500).type('text/plain').send('Internal Server Error');
});

async function start() {
  const client = new MongoClient(MONGO_URL);
  await client.connect();
  db = client.db(DB_NAME);
  app.listen(PORT, '127.0.0.1', () => {
    console.log(`ShoppyApp listening on 127.0.0.1:${PORT}`);
  });
}

start().catch((err) => {
  console.error('Failed to start ShoppyApp:', err);
  process.exit(1);
});
