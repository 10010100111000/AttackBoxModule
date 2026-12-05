'use strict';

const express = require('express');
const jwt = require('jsonwebtoken');
const bcrypt = require('bcryptjs');
const _ = require('lodash');
const { exec } = require('child_process');
const { Sequelize, DataTypes } = require('sequelize');

const JWT_SECRET = 'collect-internal-api-jwt-secret-2022';
const sequelize = new Sequelize('pollution_api', 'webapp_user', 'Str0ngP4ssw0rdB*12@1', {
  host: '127.0.0.1',
  dialect: 'mysql',
  logging: false,
  pool: { max: 5, min: 0, idle: 10000 }
});

const User = sequelize.define('User', {
  id: { type: DataTypes.INTEGER.UNSIGNED, primaryKey: true, autoIncrement: true },
  username: { type: DataTypes.STRING(64), unique: true, allowNull: false },
  password_hash: { type: DataTypes.STRING(255), allowNull: false },
  role: { type: DataTypes.STRING(16), allowNull: false, defaultValue: 'user' }
}, { tableName: 'users', timestamps: false });

const Message = sequelize.define('Message', {
  id: { type: DataTypes.INTEGER.UNSIGNED, primaryKey: true, autoIncrement: true },
  user_id: { type: DataTypes.INTEGER.UNSIGNED, allowNull: false },
  message_text: { type: DataTypes.TEXT, allowNull: false }
}, { tableName: 'messages', timestamps: false });

const app = express();
app.use(express.json({ limit: '64kb' }));

function issueToken(user) {
  return jwt.sign({ id: user.id, username: user.username, role: user.role }, JWT_SECRET, { expiresIn: '8h' });
}
function requireToken(req, res, next) {
  const header = String(req.headers.authorization || '');
  const token = header.startsWith('Bearer ') ? header.slice(7) : '';
  if (!token) return res.status(401).json({ error: 'bearer token required' });
  try {
    req.identity = jwt.verify(token, JWT_SECRET);
    return next();
  } catch (_) {
    return res.status(401).json({ error: 'invalid or expired token' });
  }
}
function requireAdmin(req, res, next) {
  if (!req.identity || req.identity.role !== 'admin') return res.status(403).json({ error: 'administrator role required' });
  return next();
}

app.get('/health', (_req, res) => res.type('text').send('ok'));
app.get('/documentation', (_req, res) => res.json({
  service: 'Collect Internal API',
  version: '1.4.2',
  endpoints: [
    'POST /auth/register',
    'POST /auth/login',
    'GET /client',
    'GET /admin/messages',
    'POST /admin/messages/send'
  ]
}));

app.post('/auth/register', async (req, res) => {
  try {
    const username = String(req.body.username || '').trim();
    const password = String(req.body.password || '');
    if (!/^[a-zA-Z0-9_.-]{3,32}$/.test(username) || password.length < 10) {
      return res.status(400).json({ error: 'invalid registration details' });
    }
    const password_hash = await bcrypt.hash(password, 10);
    const user = await User.create({ username, password_hash, role: 'user' });
    return res.status(201).json({ id: user.id, username: user.username, role: user.role });
  } catch (error) {
    return res.status(409).json({ error: 'account could not be registered' });
  }
});

app.post('/auth/login', async (req, res) => {
  const username = String(req.body.username || '');
  const password = String(req.body.password || '');
  const user = await User.findOne({ where: { username } });
  if (!user || !(await bcrypt.compare(password, user.password_hash))) {
    return res.status(401).json({ error: 'credentials rejected' });
  }
  return res.json({ token: issueToken(user), user: { id: user.id, username: user.username, role: user.role } });
});

app.get('/client', requireToken, (req, res) => {
  res.json({ id: req.identity.id, username: req.identity.username, role: req.identity.role });
});

app.get('/admin/messages', requireToken, requireAdmin, async (_req, res) => {
  const messages = await Message.findAll({ order: [['id', 'DESC']], limit: 50 });
  res.json(messages);
});

app.post('/admin/messages/send', requireToken, requireAdmin, async (req, res) => {
  const message = {
    user_id: Number(req.identity.id),
    message_text: String(req.body.message_text || 'Integration review request')
  };

  // Intentional vulnerable merge from the original application pattern.
  // The later child-process call consumes default options without a
  // null-prototype options object, preserving the server-side gadget.
  _.merge(message, req.body);

  exec('/home/victor/pollution_api/log.sh log_message', (error, stdout, stderr) => {
    if (error) {
      console.error('[message-log] child process returned an error');
    }
    if (stdout) console.log(stdout.trim());
    if (stderr) console.error(stderr.trim());
  });

  try {
    const saved = await Message.create({
      user_id: Number(message.user_id || req.identity.id),
      message_text: String(message.message_text || 'Integration review request')
    });
    return res.status(201).json({ status: 'message accepted', id: saved.id });
  } catch (error) {
    return res.status(500).json({ error: 'message could not be stored' });
  }
});

async function start() {
  await sequelize.authenticate();
  await sequelize.sync();
  app.listen(3000, '127.0.0.1', () => {
    console.log('Collect internal API listening on 127.0.0.1:3000');
  });
}
start().catch((error) => {
  console.error('Collect API startup failed:', error.message);
  process.exit(1);
});
