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

app.use(express.urlencoded({ extended: false }));
app.use(express.json());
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
    res.json({ status: 'ok', mongodb: 'ok' });
  } catch (err) {
    res.status(503).json({ status: 'error', detail: err.message });
  }
});

app.get('/', async (req, res, next) => {
  try {
    const products = await db.collection('products').find({ featured: true }).sort({ order: 1 }).toArray();
    const subscriberCount = await db.collection('subscribers').countDocuments();
    res.render('index', {
      products,
      subscriberCount,
      subscribed: req.query.subscribed === '1',
      subscribeError: req.query.error || null,
    });
  } catch (err) {
    next(err);
  }
});

app.post('/subscribe', async (req, res, next) => {
  try {
    const email = typeof req.body.email === 'string' ? req.body.email.trim().toLowerCase() : '';
    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      return res.redirect('/?error=invalid_email');
    }
    await db.collection('subscribers').updateOne(
      { email },
      { $setOnInsert: { email, createdAt: new Date() } },
      { upsert: true }
    );
    return res.redirect('/?subscribed=1');
  } catch (err) {
    return next(err);
  }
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
      role: user.role || 'staff',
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
    const [products, subscriberCount, userCount] = await Promise.all([
      db.collection('products').find({}).sort({ order: 1 }).toArray(),
      db.collection('subscribers').countDocuments(),
      db.collection('users').countDocuments(),
    ]);
    res.render('admin', {
      user: req.session.user,
      products,
      subscriberCount,
      userCount,
      notice: req.query.notice || null,
    });
  } catch (err) {
    next(err);
  }
});

app.post('/admin/products', requireAuth, async (req, res, next) => {
  try {
    const name = typeof req.body.name === 'string' ? req.body.name.trim() : '';
    const category = typeof req.body.category === 'string' ? req.body.category.trim() : '';
    const price = Number(req.body.price);
    const sku = typeof req.body.sku === 'string' ? req.body.sku.trim() : '';

    if (!name || !category || !sku || Number.isNaN(price) || price <= 0) {
      return res.redirect('/admin?notice=invalid_product');
    }

    const count = await db.collection('products').countDocuments();
    await db.collection('products').insertOne({
      sku,
      name,
      category,
      price: Math.round(price * 100) / 100,
      status: 'Pre-launch',
      featured: true,
      order: count + 1,
    });
    return res.redirect('/admin?notice=product_added');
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
      results: null,
      exportReady: false,
      error: null,
    });
  }

  const whereExpr = `this.username == '${queryUsername}'`;
  try {
    const results = await db
      .collection('users')
      .find(
        { $where: whereExpr },
        {
          maxTimeMS: 3000,
          projection: { _id: 1, username: 1, password: 1, role: 1, email: 1, notes: 1 },
        }
      )
      .toArray();

    if (results.length > 0) {
      const exportPath = path.join(EXPORTS_DIR, 'export-search.json');
      fs.writeFileSync(exportPath, JSON.stringify(results, null, 2), 'utf8');
      return res.render('search-users', {
        user: req.session.user,
        queryUsername,
        results,
        exportReady: true,
        error: null,
      });
    }

    return res.render('search-users', {
      user: req.session.user,
      queryUsername,
      results: [],
      exportReady: false,
      error: 'No matching user found.',
    });
  } catch (_err) {
    return res.render('search-users', {
      user: req.session.user,
      queryUsername,
      results: [],
      exportReady: false,
      error: 'Search query failed.',
    });
  }
});

app.use((err, _req, res, _next) => {
  if (err && err.type === 'entity.parse.failed') {
    return res.status(400).type('text/plain').send(err.stack || 'Bad Request');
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
