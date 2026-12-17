const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { spawn } = require('child_process');
const net = require('net');
const express = require('express');
const cookieParser = require('cookie-parser');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const multer = require('multer');
const { MongoClient, ObjectId } = require('mongodb');
const { buildSchema, graphql } = require('graphql');

const MONGO_URL = process.env.OVERGRAPH_MONGO_URL || 'mongodb://127.0.0.1:27017/overgraph';
const PORT = Number(process.env.OVERGRAPH_PORT || 8080);
const JWT_SECRET = fs.readFileSync(process.env.OVERGRAPH_JWT_SECRET_FILE || '/var/lib/overgraph/jwt-secret', 'utf8').trim();
const ADMIN_SESSION_SECRET = fs.readFileSync(process.env.OVERGRAPH_ADMIN_SESSION_SECRET_FILE || '/var/lib/overgraph/admin-session-secret', 'utf8').trim();
const UPLOAD_DIR = process.env.OVERGRAPH_UPLOAD_DIR || '/var/lib/overgraph/uploads';
const OUTPUT_DIR = process.env.OVERGRAPH_OUTPUT_DIR || '/var/lib/overgraph/processed';
const PUBLIC_ROOT = '/opt/overgraph/public';
const API_ORIGINS = new Set(['http://graph.ttp', 'http://internal.graph.ttp']);

fs.mkdirSync(UPLOAD_DIR, { recursive: true });
fs.mkdirSync(OUTPUT_DIR, { recursive: true });

const client = new MongoClient(MONGO_URL, { serverSelectionTimeoutMS: 5000 });
const app = express();
app.disable('x-powered-by');
app.use((req, res, next) => {
  const origin = req.headers.origin;
  if (origin && API_ORIGINS.has(origin)) {
    res.setHeader('Access-Control-Allow-Origin', origin);
    res.setHeader('Access-Control-Allow-Credentials', 'true');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type, admintoken');
    res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
    res.setHeader('Vary', 'Origin');
  }
  if (req.method === 'OPTIONS') return res.status(204).end();
  next();
});
app.use(express.json({ limit: '3mb' }));
app.use(express.text({ type: 'text/plain', limit: '3mb' }));
app.use(cookieParser());

function getDb() {
  return client.db('overgraph');
}

function asObjectId(value) {
  try {
    return new ObjectId(String(value));
  } catch (_error) {
    return null;
  }
}

function publicUser(user, viewer) {
  if (!user) return null;
  const isSelf = viewer && String(viewer._id) === String(user._id);
  return {
    id: String(user._id),
    username: user.username,
    email: user.email,
    admin: Boolean(user.admin),
    firstname: user.firstname || '',
    lastname: user.lastname || '',
    adminToken: user.admin && isSelf ? user.adminToken : null
  };
}

async function currentUser(req) {
  const token = req.cookies.auth;
  if (!token) return null;
  try {
    const claims = jwt.verify(token, JWT_SECRET);
    const id = asObjectId(claims.sub);
    if (!id) return null;
    return await getDb().collection('users').findOne({ _id: id });
  } catch (_error) {
    return null;
  }
}

async function requireAdminSession(req, res, next) {
  try {
    const token = req.cookies.admin_session;
    if (!token) return res.status(401).json({ error: 'Administrator sign-in required' });
    const claims = jwt.verify(token, ADMIN_SESSION_SECRET);
    const id = asObjectId(claims.sub);
    if (!id) return res.status(401).json({ error: 'Invalid administrator session' });
    const admin = await getDb().collection('users').findOne({ _id: id, admin: true });
    if (!admin) return res.status(403).json({ error: 'Administrator access denied' });
    req.admin = admin;
    next();
  } catch (_error) {
    return res.status(401).json({ error: 'Administrator session expired' });
  }
}

function cookieOptions(maxAge, req) {
  const options = {
    httpOnly: true,
    secure: false,
    sameSite: 'lax',
    path: '/',
    maxAge
  };
  const host = String(req.headers.host || '').split(':')[0].toLowerCase();
  if (!net.isIP(host)) options.domain = '.graph.ttp';
  return options;
}

function cookieClearOptions(req) {
  const options = { path: '/' };
  const host = String(req.headers.host || '').split(':')[0].toLowerCase();
  if (!net.isIP(host)) options.domain = '.graph.ttp';
  return options;
}

const schema = buildSchema(
  'type User { id: ID! username: String! email: String! admin: Boolean! firstname: String lastname: String adminToken: String }\n' +
  'type Task { id: ID! title: String! description: String! dueDate: String! Assignedto: ID! }\n' +
  'type Message { id: ID! fromUserName: String! toUserName: String! text: String! read: Boolean! createdAt: String! }\n' +
  'type Query { me: User tasks(username: String!): [Task!]! inbox: [Message!]! }\n' +
  'type Mutation { login(email: String!, password: String!): User update(newusername: String!, id: ID!, firstname: String!, lastname: String!): User sendMessage(to: String!, text: String!): Message markRead(id: ID!): Boolean! }'
);

async function executeGraphql(req, res) {
  let body = req.body;
  if (typeof body === 'string') {
    try {
      body = JSON.parse(body);
    } catch (_error) {
      return res.status(400).json({ errors: [{ message: 'Invalid JSON request body' }] });
    }
  }
  if (!body || typeof body.query !== 'string') {
    return res.status(400).json({ errors: [{ message: 'A GraphQL query is required' }] });
  }

  const db = getDb();
  const viewer = await currentUser(req);
  const rootValue = {
    me: () => publicUser(viewer, viewer),

    login: async ({ email, password }) => {
      if (typeof email !== 'string' || typeof password !== 'string') {
        throw new Error('Invalid email or password');
      }
      const account = await db.collection('users').findOne({ email: email.toLowerCase() });
      if (!account || !(await bcrypt.compare(password, account.passwordHash))) {
        throw new Error('Invalid email or password');
      }
      const session = jwt.sign({ sub: String(account._id) }, JWT_SECRET, { expiresIn: '8h' });
      res.cookie('auth', session, cookieOptions(8 * 60 * 60 * 1000, req));
      return publicUser(account, account);
    },

    tasks: async ({ username }) => {
      if (!viewer) throw new Error('Authentication required');
      const account = await db.collection('users').findOne({ username });
      if (!account) return [];
      const records = await db.collection('tasks')
        .find({ assignedTo: account._id })
        .sort({ createdAt: 1 })
        .toArray();
      return records.map((task) => ({
        id: String(task._id),
        title: task.title,
        description: task.description,
        dueDate: task.dueDate,
        Assignedto: String(task.assignedTo)
      }));
    },

    inbox: async () => {
      if (!viewer) throw new Error('Authentication required');
      const records = await db.collection('messages')
        .find({ toUserId: viewer._id })
        .sort({ createdAt: -1 })
        .limit(100)
        .toArray();
      return records.map((message) => ({
        id: String(message._id),
        fromUserName: message.fromUserName,
        toUserName: message.toUserName,
        text: message.text,
        read: Boolean(message.read),
        createdAt: message.createdAt.toISOString()
      }));
    },

    update: async ({ newusername, id, firstname, lastname }) => {
      console.log('[overgraph] profile update resolver', { origin: req.headers.origin || '', viewer: viewer ? viewer.username : null, target: String(id || '') });
      if (!viewer) throw new Error('Authentication required');
      const targetId = asObjectId(id);
      if (!targetId || String(targetId) !== String(viewer._id)) {
        throw new Error('You may only update your own profile');
      }
      if (typeof firstname !== 'string' || typeof lastname !== 'string') {
        throw new Error('Profile names must be strings');
      }
      if (firstname.length > 512 || lastname.length > 512) {
        throw new Error('Profile name is too long');
      }
      const updated = await db.collection('users').findOneAndUpdate(
        { _id: viewer._id },
        { $set: { firstname, lastname, username: viewer.username, updatedAt: new Date() } },
        { returnDocument: 'after' }
      );
      return publicUser(updated, viewer);
    },

    sendMessage: async ({ to, text }) => {
      if (!viewer) throw new Error('Authentication required');
      if (typeof to !== 'string' || typeof text !== 'string' || text.length > 4096) {
        throw new Error('Invalid message');
      }
      const recipient = await db.collection('users').findOne({
        $or: [{ email: to.toLowerCase() }, { username: to }]
      });
      if (!recipient) throw new Error('Recipient not found');
      const record = {
        fromUserId: viewer._id,
        fromUserName: viewer.username,
        toUserId: recipient._id,
        toUserName: recipient.username,
        text,
        read: false,
        createdAt: new Date()
      };
      const inserted = await db.collection('messages').insertOne(record);
      return {
        id: String(inserted.insertedId),
        fromUserName: record.fromUserName,
        toUserName: record.toUserName,
        text: record.text,
        read: false,
        createdAt: record.createdAt.toISOString()
      };
    },

    markRead: async ({ id }) => {
      if (!viewer) throw new Error('Authentication required');
      const messageId = asObjectId(id);
      if (!messageId) return false;
      const result = await db.collection('messages').updateOne(
        { _id: messageId, toUserId: viewer._id },
        { $set: { read: true } }
      );
      return result.modifiedCount === 1 || result.matchedCount === 1;
    }
  };

  const result = await graphql({
    schema,
    source: body.query,
    rootValue,
    contextValue: { req, res, viewer, db },
    variableValues: body.variables,
    operationName: body.operationName
  });
  if (result.errors && result.errors.length) {
    console.error('[overgraph] GraphQL resolver errors:', result.errors.map((error) => error.message).join('; '));
  }
  res.json(result);
}

app.get('/healthz', async (_req, res) => {
  try {
    await getDb().admin().ping();
    res.json({ web: 'ok', mongodb: 'ok' });
  } catch (_error) {
    res.status(503).json({ web: 'ok', mongodb: 'unavailable' });
  }
});

app.post('/api/code', async (req, res) => {
  const email = typeof req.body?.email === 'string' ? req.body.email.toLowerCase() : '';
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
    return res.status(400).json({ result: 'Invalid email' });
  }
  const code = String(crypto.randomInt(100000, 999999));
  const now = new Date();
  await getDb().collection('otp_codes').deleteMany({ email });
  await getDb().collection('otp_codes').insertOne({
    email,
    code,
    attempts: 0,
    expiresAt: new Date(now.getTime() + 5 * 60 * 1000),
    createdAt: now
  });
  res.json({ result: 'Code sent' });
});

app.post('/api/verify', async (req, res) => {
  const email = typeof req.body?.email === 'string' ? req.body.email.toLowerCase() : '';
  const code = req.body?.code;
  if (!email || typeof code === 'undefined') {
    return res.status(400).json({ result: 'Invalid email' });
  }

  // Intentionally vulnerable: the JSON value is passed directly into a native
  // MongoDB query. A nested operator object retains MongoDB query semantics.
  const record = await getDb().collection('otp_codes').findOne({
    email,
    code,
    expiresAt: { $gt: new Date() }
  });

  if (!record) {
    const previous = await getDb().collection('otp_codes').findOne({ email });
    if (!previous || previous.attempts >= 3) {
      await getDb().collection('otp_codes').deleteMany({ email });
      return res.status(200).json({ result: 'Invalid email' });
    }
    await getDb().collection('otp_codes').updateOne(
      { _id: previous._id },
      { $inc: { attempts: 1 } }
    );
    return res.status(200).json({ result: 'Invalid Code' });
  }

  await getDb().collection('verified_emails').updateOne(
    { email },
    { $set: { email, verifiedAt: new Date() } },
    { upsert: true }
  );
  res.json({ result: 'Email verified' });
});

app.post('/api/register', async (req, res) => {
  const { email, username, password, confirmPassword } = req.body || {};
  if (![email, username, password, confirmPassword].every((value) => typeof value === 'string')) {
    return res.status(400).json({ result: 'Invalid registration details' });
  }
  const normalizedEmail = email.toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(normalizedEmail) ||
      !/^[a-zA-Z0-9_.-]{3,32}$/.test(username) ||
      password.length < 8 || password !== confirmPassword) {
    return res.status(400).json({ result: 'Invalid registration details' });
  }

  const verified = await getDb().collection('verified_emails').findOne({ email: normalizedEmail });
  if (!verified) return res.status(403).json({ result: 'Email verification required' });

  const exists = await getDb().collection('users').findOne({
    $or: [{ email: normalizedEmail }, { username }]
  });
  if (exists) return res.status(409).json({ result: 'Account already exists' });

  const passwordHash = await bcrypt.hash(password, 12);
  const inserted = await getDb().collection('users').insertOne({
    email: normalizedEmail,
    username,
    passwordHash,
    admin: false,
    firstname: '',
    lastname: '',
    createdAt: new Date()
  });
  await getDb().collection('messages').insertOne({
    fromUserId: null,
    fromUserName: 'Welcome Desk',
    toUserId: inserted.insertedId,
    toUserName: username,
    text: 'Welcome to OneGraph Portal. Your private onboarding reference: ' +
      fs.readFileSync('/opt/overgraph/seeds/account.txt', 'utf8').trim(),
    read: false,
    createdAt: new Date()
  });
  await getDb().collection('verified_emails').deleteOne({ email: normalizedEmail });
  await getDb().collection('otp_codes').deleteMany({ email: normalizedEmail });
  res.json({ result: 'Registration complete' });
});

app.post('/api/logout', (_req, res) => {
  res.clearCookie('auth', cookieClearOptions(req));
  res.clearCookie('admin_session', cookieClearOptions(req));
  res.json({ ok: true });
});

app.post('/api/admin/session', async (req, res) => {
  const token = typeof req.body?.adminToken === 'string' ? req.body.adminToken : '';
  const admin = await getDb().collection('users').findOne({ admin: true, adminToken: token });
  if (!admin) return res.status(401).json({ error: 'Invalid administrator credential' });

  const session = jwt.sign({ sub: String(admin._id), role: 'admin' }, ADMIN_SESSION_SECRET, {
    expiresIn: '4h'
  });
  res.cookie('admin_session', session, cookieOptions(4 * 60 * 60 * 1000, req));
  res.json({ ok: true });
});

app.post('/api/admin/logout', (_req, res) => {
  res.clearCookie('admin_session', { domain: '.graph.ttp', path: '/' });
  res.json({ ok: true });
});

app.get('/api/admin/overview', requireAdminSession, async (_req, res) => {
  const [users, notices, uploads] = await Promise.all([
    getDb().collection('users').countDocuments(),
    getDb().collection('notices').countDocuments(),
    getDb().collection('uploads').countDocuments()
  ]);
  res.json({ users, notices, uploads, service: 'OneGraph Management' });
});

app.get('/api/admin/notices', requireAdminSession, async (_req, res) => {
  const notices = await getDb().collection('notices')
    .find({})
    .sort({ createdAt: -1 })
    .limit(100)
    .toArray();
  res.json(notices.map((notice) => ({
    id: String(notice._id),
    title: notice.title,
    body: notice.body,
    visibility: notice.visibility,
    createdAt: notice.createdAt.toISOString()
  })));
});

app.post('/api/admin/notices', requireAdminSession, async (req, res) => {
  const { title, body, visibility } = req.body || {};
  if (typeof title !== 'string' || typeof body !== 'string' ||
      !title.trim() || !body.trim() || title.length > 160 || body.length > 12000) {
    return res.status(400).json({ error: 'Invalid notice details' });
  }
  const record = {
    title: title.trim(),
    body,
    visibility: visibility === 'public' ? 'public' : 'private',
    createdAt: new Date(),
    updatedAt: new Date(),
    createdBy: String(req.admin._id)
  };
  const inserted = await getDb().collection('notices').insertOne(record);
  res.status(201).json({
    id: String(inserted.insertedId),
    title: record.title,
    body: record.body,
    visibility: record.visibility,
    createdAt: record.createdAt.toISOString()
  });
});

app.put('/api/admin/notices/:id', requireAdminSession, async (req, res) => {
  const id = asObjectId(req.params.id);
  const { title, body, visibility } = req.body || {};
  if (!id || typeof title !== 'string' || typeof body !== 'string' ||
      !title.trim() || !body.trim() || title.length > 160 || body.length > 12000) {
    return res.status(400).json({ error: 'Invalid notice details' });
  }
  const result = await getDb().collection('notices').findOneAndUpdate(
    { _id: id },
    { $set: { title: title.trim(), body, visibility: visibility === 'public' ? 'public' : 'private', updatedAt: new Date() } },
    { returnDocument: 'after' }
  );
  if (!result) return res.status(404).json({ error: 'Notice not found' });
  res.json({ id: String(result._id), title: result.title, body: result.body, visibility: result.visibility });
});

app.delete('/api/admin/notices/:id', requireAdminSession, async (req, res) => {
  const id = asObjectId(req.params.id);
  if (!id) return res.status(400).json({ error: 'Invalid notice id' });
  const result = await getDb().collection('notices').deleteOne({ _id: id });
  if (!result.deletedCount) return res.status(404).json({ error: 'Notice not found' });
  res.json({ deleted: true });
});

app.get('/api/admin/uploads', requireAdminSession, async (_req, res) => {
  const records = await getDb().collection('uploads')
    .find({})
    .sort({ createdAt: -1 })
    .limit(100)
    .toArray();
  res.json(records.map((record) => ({
    id: String(record._id),
    filename: record.filename,
    status: record.status,
    createdAt: record.createdAt.toISOString(),
    error: record.error || null
  })));
});

app.get('/api/admin/reports', requireAdminSession, async (_req, res) => {
  const [noticeCount, uploadCount, failedCount] = await Promise.all([
    getDb().collection('notices').countDocuments(),
    getDb().collection('uploads').countDocuments(),
    getDb().collection('uploads').countDocuments({ status: 'failed' })
  ]);
  res.json({
    generatedAt: new Date().toISOString(),
    noticeCount,
    uploadCount,
    failedUploadCount: failedCount,
    status: 'Operational'
  });
});

const storage = multer.diskStorage({
  destination: (_req, _file, callback) => callback(null, UPLOAD_DIR),
  filename: (_req, file, callback) => {
    const extension = path.extname(file.originalname || '').slice(0, 12).replace(/[^.a-zA-Z0-9]/g, '');
    callback(null, crypto.randomBytes(12).toString('hex') + extension);
  }
});
const upload = multer({
  storage,
  limits: { fileSize: 90 * 1024 * 1024, files: 1 }
});

async function requireUploadToken(req, res, next) {
  const token = req.get('admintoken') || '';
  const admin = await getDb().collection('users').findOne({ admin: true, adminToken: token });
  if (!admin) return res.status(401).json({ result: 'Invalid Token' });
  req.uploadAdmin = admin;
  next();
}

function processVideo(recordId, inputPath, outputPath) {
  const args = [
    '-hide_banner', '-loglevel', 'error', '-y',
    // FFmpeg 2.8.4 predates the protocol_whitelist option. Its HLS demuxer
    // resolves nested protocols using the compiled-in protocol handlers.
    '-i', inputPath,
    '-c:v', 'mpeg4', '-q:v', '5',
    '-an',
    outputPath
  ];
  const child = spawn('/usr/local/bin/ffmpeg', args, { stdio: ['ignore', 'ignore', 'pipe'] });
  let diagnostic = '';
  child.stderr.on('data', (chunk) => {
    diagnostic = (diagnostic + chunk.toString()).slice(-2400);
  });
  const timeout = setTimeout(() => child.kill('SIGKILL'), 90000);
  child.on('close', async (code) => {
    clearTimeout(timeout);
    if (code !== 0) console.error('[overgraph-ffmpeg] processing failed', { code, diagnostic });
    await getDb().collection('uploads').updateOne(
      { _id: recordId },
      { $set: { status: code === 0 ? 'complete' : 'failed', error: code === 0 ? null : 'Media processing failed', completedAt: new Date() } }
    ).catch(() => {});
  });
  child.on('error', async () => {
    clearTimeout(timeout);
    await getDb().collection('uploads').updateOne(
      { _id: recordId },
      { $set: { status: 'failed', error: 'Media processor unavailable', completedAt: new Date() } }
    ).catch(() => {});
  });
}

app.post('/admin/video/upload', requireUploadToken, upload.single('file'), async (req, res) => {
  if (!req.file) return res.status(400).json({ result: 'No video selected' });
  const record = {
    filename: path.basename(req.file.originalname || 'upload.bin'),
    storedName: req.file.filename,
    status: 'queued',
    createdBy: String(req.uploadAdmin._id),
    createdAt: new Date(),
    error: null
  };
  const inserted = await getDb().collection('uploads').insertOne(record);
  const outputPath = path.join(OUTPUT_DIR, inserted.insertedId.toString() + '.mp4');
  processVideo(inserted.insertedId, req.file.path, outputPath);
  res.status(202).json({ result: 'Video queued for processing', id: String(inserted.insertedId) });
});

app.post('/graphql', async (req, res) => {
  try {
    await executeGraphql(req, res);
  } catch (_error) {
    res.status(500).json({ errors: [{ message: 'GraphQL request failed' }] });
  }
});

app.get('/graphql', (_req, res) => {
  res.sendFile(path.join(PUBLIC_ROOT, 'api', 'playground.html'));
});

app.get('/app.js', (_req, res) => res.sendFile(path.join(PUBLIC_ROOT, 'spa', 'app.js')));
app.get('/style.css', (_req, res) => res.sendFile(path.join(PUBLIC_ROOT, 'spa', 'style.css')));
app.use('/assets', express.static(path.join(PUBLIC_ROOT, 'spa', 'assets'), { index: false }));
app.use('/partials', express.static(path.join(PUBLIC_ROOT, 'spa', 'partials'), { index: false }));
app.use('/graph-assets', express.static(path.join(PUBLIC_ROOT, 'graph', 'assets'), { index: false }));

app.get('*', (req, res) => {
  const host = String(req.headers.host || '').split(':')[0].toLowerCase();
  // The account-registration Challenge starts directly from the target IP.
  // Serve the employee portal on the default IP Host without a DNS dependency.
  if (net.isIP(host)) {
    return res.sendFile(path.join(PUBLIC_ROOT, 'spa', 'index.html'));
  }
  if (host === 'graph.ttp') {
    return res.sendFile(path.join(PUBLIC_ROOT, 'graph', 'index.html'));
  }
  if (host === 'internal-api.graph.ttp') {
    return res.sendFile(path.join(PUBLIC_ROOT, 'api', 'playground.html'));
  }
  if (host === 'internal.graph.ttp') {
    return res.sendFile(path.join(PUBLIC_ROOT, 'spa', 'index.html'));
  }
  res.status(404).type('text/plain').send('Unknown virtual host');
});

async function main() {
  await client.connect();
  await getDb().admin().ping();
  // The application API is private to the container namespace; Nginx is the only HTTP entry point.
  app.listen(PORT, '127.0.0.1', () => {
    console.log('OverGraph application listening on ' + PORT);
  });
}

main().catch((error) => {
  console.error('OverGraph startup failed:', error.message);
  process.exit(1);
});
