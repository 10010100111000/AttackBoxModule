'use strict';

const express = require('express');
const bodyParser = require('body-parser');
const jwt = require('jsonwebtoken');
const _ = require('lodash');
const { exec } = require('child_process');
const { User, Message, sequelize } = require('./db');

const SECRET = 'JWT_COLLECT_124_SECRET_KEY';
const app = express();
app.use(bodyParser.json({ limit: '64kb' }));

function signToken(payload) {
  return jwt.sign(payload, SECRET, { expiresIn: 3600 });
}
function decodeToken(token) {
  try {
    return jwt.verify(token, SECRET);
  } catch (_) {
    return false;
  }
}
function tokenFrom(req) {
  return decodeToken(String(req.headers['x-access-token'] || ''));
}

const client = express.Router();
client.use(async (req, res, next) => {
  const token = tokenFrom(req);
  if (!token || !token.user || !token.role) {
    return res.status(401).json({ Status: 'Error', Message: 'Invalid token' });
  }
  const user = await User.findOne({ where: { username: token.user, role: token.role } });
  if (!user || user.username !== token.user) {
    return res.status(401).json({ Status: 'Error', Message: 'User not found' });
  }
  req.identity = token;
  return next();
});
client.post('/', (_req, res) => {
  res.json({ Status: 'Ok', Message: 'This route is under development' });
});

const auth = express.Router();
auth.post('/register', async (req, res) => {
  if (!req.body.username || !req.body.password) {
    return res.status(400).json({ Status: 'Error', Message: 'Missing parameters' });
  }
  const username = String(req.body.username);
  const existing = await User.findOne({ where: { username } });
  if (existing) {
    return res.status(409).json({ Status: 'This user already exists' });
  }
  await User.create({
    username,
    password: String(req.body.password),
    role: 'user'
  });
  exec('/home/victor/pollution_api/log.sh log_register');
  return res.json({ Status: 'Ok' });
});
auth.post('/login', async (req, res) => {
  if (!req.body.username || !req.body.password) {
    return res.status(400).json({ Status: 'Error', Message: 'Missing parameters' });
  }
  const user = await User.findOne({
    where: { username: String(req.body.username), password: String(req.body.password) }
  });
  if (!user) {
    return res.status(401).json({ Status: 'Error', Message: 'Invalid credentials' });
  }
  exec('/home/victor/pollution_api/log.sh log_login');
  const token = signToken({ user: user.username, is_auth: true, role: user.role });
  return res.json({ Status: 'Ok', Header: { 'x-access-token': token } });
});

const admin = express.Router();
admin.use(async (req, res, next) => {
  const token = tokenFrom(req);
  if (!token) {
    return res.status(401).json({ Status: 'Error', Message: 'Invalid token' });
  }
  const user = await User.findOne({ where: { username: token.user, role: token.role } });
  if (!user || user.username !== token.user || user.role !== 'admin' || token.role !== 'admin') {
    return res.status(403).json({ Status: 'Error', Message: 'Administrator access required' });
  }
  req.identity = token;
  return next();
});
admin.get('/', (_req, res) => {
  res.json({ Status: 'Ok', Message: 'Read documentation from api in /documentation' });
});
admin.post('/messages', async (req, res) => {
  let records;
  if (req.body.id) {
    records = await Message.findAll({ where: { id: req.body.id } });
  } else {
    records = await Message.findAll({ raw: true });
  }
  return res.json(records.map((record) => ({
    ID: record.id,
    Message: JSON.parse(record.text)
  })));
});
admin.post('/messages/send', async (req, res) => {
  const token = req.identity;
  if (!req.body.text) {
    return res.json({ Status: 'Error', Message: 'Parameter text not found' });
  }

  const message = {
    user_sent: token.user,
    title: 'Message for admins'
  };

  // Intentionally vulnerable: lodash 4.17.4 deep-merges the JSON body into
  // a normal object. The subsequent child_process.exec call consumes options
  // that inherit from Object.prototype.
  _.merge(message, req.body);

  exec('/home/victor/pollution_api/log.sh log_message');
  Message.create({
    text: JSON.stringify(message),
    user_sent: token.user
  }).catch((error) => {
    // The original route does not wait for persistence before responding.
    // Keep the request lifecycle independent from an asynchronous ORM error:
    // the message-execution path has already run above.
    console.error('[messages] persistence failed:', error.message);
  });
  return res.json({ Status: 'Ok' });
});

const documentation = express.Router();
documentation.get('/', (_req, res) => {
  res.json([
    { Route: '/', Method: 'GET', Parameters: 'None' },
    { Route: '/auth/register', Method: 'POST', Parameters: 'username, password' },
    { Route: '/auth/login', Method: 'POST', Parameters: 'username, password' },
    { Route: '/client', Method: 'POST', Parameters: 'x-access-token' },
    { Route: '/admin/messages', Method: 'POST', Parameters: 'id (optional)' },
    { Route: '/admin/messages/send', Method: 'POST', Parameters: 'text' }
  ]);
});

app.get('/', (_req, res) => {
  res.json({ Status: 'Ok', Message: 'Read documentation from api in /documentation' });
});
app.get('/health', (_req, res) => res.type('text').send('ok'));
app.use('/documentation', documentation);
app.use('/auth', auth);
app.use('/client', client);
app.use('/admin', admin);

async function start() {
  await sequelize.authenticate();
  await sequelize.sync();
  app.listen(3000, '127.0.0.1', () => {
    console.log('Listen on http://localhost:3000');
  });
}
start().catch((error) => {
  console.error('Collect API startup failed:', error.message);
  process.exit(1);
});
