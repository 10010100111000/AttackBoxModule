const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const express = require('express');
const bodyParser = require('body-parser');
const session = require('express-session');
const mongoose = require('mongoose');
const User = require('./models/User');
const Product = require('./models/Product');

const PORT = Number(process.env.PORT || 3000);
const MONGO_URL = process.env.MONGO_URL || 'mongodb://127.0.0.1:27017/shoppy';
const DB_NAME = process.env.MONGO_DB || 'shoppy';
const SESSION_SECRET = process.env.SESSION_SECRET || crypto.randomBytes(32).toString('hex');
const PUBLIC_DIR = process.env.PUBLIC_DIR || path.join(__dirname, '..', 'public');
const EXPORTS_DIR = process.env.EXPORTS_DIR || path.join(__dirname, '..', 'data', 'exports');

fs.mkdirSync(EXPORTS_DIR, { recursive: true, mode: 0o700 });
mongoose.set('strictQuery', false);

const app = express();
app.disable('x-powered-by');
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));
app.use(bodyParser.urlencoded({ extended: true }));
app.use(bodyParser.json());
app.use(session({
  secret: SESSION_SECRET,
  resave: false,
  saveUninitialized: false,
  cookie: { httpOnly: true },
}));
app.use(express.static(PUBLIC_DIR, { index: false }));

function md5(value) {
  return crypto.createHash('md5').update(String(value || '')).digest('hex');
}

function requireAuth(req, res, next) {
  if (!req.session || !req.session.username) return res.redirect('/login');
  return next();
}

app.get('/healthz', async (_req, res) => {
  try {
    await mongoose.connection.db.admin().ping();
    return res.json({ status: 'ok', mongodb: 'ok' });
  } catch (_err) {
    return res.status(503).json({ status: 'error' });
  }
});

app.get('/', (_req, res) => res.render('index'));

app.get('/login', (req, res) => {
  if (req.session && req.session.username) return res.redirect('/admin');
  return res.render('login', { error: req.query.error || null });
});

app.post('/login', async (req, res) => {
  const { username, password } = req.body || {};
  if (typeof username !== 'string' || typeof password !== 'string' || !username) {
    return res.redirect('/login?error=WrongCredentials');
  }

  const passwordHash = md5(password);
  const whereExpr = "this.username === '" + username + "' && this.password === '" + passwordHash + "'";
  try {
    const result = await User.find({ $where: whereExpr }).maxTimeMS(350).exec();
    if (result.length === 0) return res.redirect('/login?error=WrongCredentials');

    req.session.username = req.body.username;
    return req.session.save((error) => {
      if (error) return res.redirect('/login?error=WrongCredentials');
      return res.redirect('/admin');
    });
  } catch (_err) {
    return res.redirect('/login?error=WrongCredentials');
  }
});

app.get('/admin', requireAuth, async (_req, res, next) => {
  try {
    const products = await Product.find({}).sort({ _id: 1 }).lean().exec();
    return res.render('admin', { products });
  } catch (err) {
    return next(err);
  }
});

app.get('/admin/search-users', requireAuth, async (req, res) => {
  const queryUsername = typeof req.query.username === 'string' ? req.query.username : '';
  if (!queryUsername) return res.render('search-users', { exportReady: false, error: null });

  const whereExpr = "this.username == '" + queryUsername + "'";
  try {
    const results = await User.find({ $where: whereExpr }).exec();
    if (results.length === 0) {
      return res.render('search-users', { exportReady: false, error: 'No matching user found.' });
    }

    fs.writeFileSync(
      path.join(EXPORTS_DIR, 'export-search.json'),
      JSON.stringify(results, null, 2),
      { encoding: 'utf8', mode: 0o600 }
    );
    return res.render('search-users', { exportReady: true, error: null });
  } catch (_err) {
    return res.render('search-users', { exportReady: false, error: 'Search query failed.' });
  }
});

// Keep the original export URL, but require the application session established by login.
app.get('/exports/export-search.json', requireAuth, (req, res, next) => {
  const exportPath = path.join(EXPORTS_DIR, 'export-search.json');
  if (!fs.existsSync(exportPath)) return res.status(404).type('text/plain').send('Not Found');
  res.set('Cache-Control', 'private, no-store');
  res.set('X-Content-Type-Options', 'nosniff');
  return res.download(exportPath, 'export-search.json', (err) => {
    if (err && !res.headersSent) next(err);
  });
});

async function start() {
  await mongoose.connect(MONGO_URL, { dbName: DB_NAME, serverSelectionTimeoutMS: 5000 });
  app.listen(PORT, '127.0.0.1', () => console.log('ShoppyApp listening on 127.0.0.1:' + PORT));
}

start().catch((err) => {
  console.error('Failed to start ShoppyApp:', err);
  process.exit(1);
});
