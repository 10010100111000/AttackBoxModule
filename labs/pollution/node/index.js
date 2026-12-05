'use strict';

const express = require('express');
const jwt = require('jsonwebtoken');
const _ = require('lodash');
const { exec } = require('child_process');
const { Sequelize, DataTypes } = require('sequelize');

const SECRET = 'JWT_COLLECT_124_SECRET_KEY';
const sequelize = new Sequelize('pollution_api', 'webapp_user', 'Str0ngP4ssw0rdB*12@1', {
  host: '127.0.0.1',
  dialect: 'mysql',
  logging: false
});

const User = sequelize.define('User', {
  id: { type: DataTypes.INTEGER.UNSIGNED, primaryKey: true, autoIncrement: true },
  username: { type: DataTypes.STRING(64), unique: true, allowNull: false },
  password: { type: DataTypes.STRING(255), allowNull: false },
  role: { type: DataTypes.STRING(16), allowNull: false, defaultValue: 'user' }
}, { tableName: 'users' });

const Message = sequelize.define('Message', {
  id: { type: DataTypes.INTEGER.UNSIGNED, primaryKey: true, autoIncrement: true },
  text: { type: DataTypes.TEXT, allowNull: false },
  user_sent: { type: DataTypes.STRING(64), allowNull: false }
}, { tableName: 'messages' });

const app = express();
app.use(express.json({ limit: '64kb' }));

function signToken(user) {
  return jwt.sign({ user: user.username, is_auth: true, role: user.role }, SECRET, { expiresIn: 3600 });
}
function decodeToken(token) {
  try { return jwt.verify(token, SECRET); } catch (_) { return false; }
}
async function requireIdentity(req, res, next) {
  const decoded = decodeToken(String(req.headers['x-access-token'] || ''));
  if (!decoded) return res.status(401).json({ Status: 'Error', Message: 'Invalid token' });
  const user = await User.findOne({ where: { username: decoded.user, role: decoded.role } });
  if (!user || user.username !== decoded.user) return res.status(401).json({ Status: 'Error', Message: 'User not found' });
  req.identity = decoded;
  return next();
}
async function requireAdmin(req, res, next) {
  const decoded = decodeToken(String(req.headers['x-access-token'] || ''));
  if (!decoded) return res.status(401).json({ Status: 'Error', Message: 'Invalid token' });
  const user = await User.findOne({ where: { username: decoded.user, role: decoded.role } });
  if (!user || user.role !== 'admin' || decoded.role !== 'admin') {
    return res.status(403).json({ Status: 'Error', Message: 'Administrator access required' });
  }
  req.identity = decoded;
  return next();
}

app.get('/', (_req, res) => {
  res.json({ Status: 'Ok', Message: 'Read documentation from api in /documentation' });
});
app.get('/health', (_req, res) => res.type('text').send('ok'));
app.get('/documentation', (_req, res) => {
  res.json([
    { Route: '/', Method: 'GET', Parameters: 'None' },
    { Route: '/auth/register', Method: 'POST', Parameters: 'username, password' },
    { Route: '/auth/login', Method: 'POST', Parameters: 'username, password' },
    { Route: '/client', Method: 'POST', Parameters: 'x-access-token' },
    { Route: '/admin/messages', Method: 'POST', Parameters: 'id (optional)' },
    { Route: '/admin/messages/send', Method: 'POST', Parameters: 'text' }
  ]);
});

app.post('/auth/register', async (req, res) => {
  const username = String(req.body.username || '').trim();
  const password = String(req.body.password || '');
  if (!username || !password) return res.status(400).json({ Status: 'Error', Message: 'Missing parameters' });
  const existing = await User.findOne({ where: { username } });
  if (existing) return res.status(409).json({ Status: 'This user already exists' });
  await User.create({ username, password, role: 'user' });
  exec('/home/victor/pollution_api/log.sh log_register');
  return res.json({ Status: 'Ok' });
});

app.post('/auth/login', async (req, res) => {
  const username = String(req.body.username || '');
  const password = String(req.body.password || '');
  const user = await User.findOne({ where: { username, password } });
  if (!user) return res.status(401).json({ Status: 'Error', Message: 'Invalid credentials' });
  exec('/home/victor/pollution_api/log.sh log_login');
  const token = signToken(user);
  return res.json({ Status: 'Ok', Header: { 'x-access-token': token } });
});

app.post('/client', requireIdentity, (_req, res) => {
  res.json({ Status: 'Ok', Message: 'This route is under development' });
});

app.use('/admin', requireAdmin);
app.get('/admin', (_req, res) => {
  res.json({ Status: 'Ok', Message: 'Read documentation from api in /documentation' });
});
app.post('/admin/messages', async (req, res) => {
  let result;
  if (req.body.id) {
    result = await Message.findAll({ where: { id: req.body.id }, raw: true });
  } else {
    result = await Message.findAll({ raw: true });
  }
  return res.json(result.map((row) => ({ ID: row.id, Message: JSON.parse(row.text) })));
});
app.post('/admin/messages/send', async (req, res) => {
  if (!req.body.text) return res.json({ Status: 'Error', Message: 'Parameter text not found' });
  const message = { user_sent: req.identity.user, title: 'Message for admins' };
  _.merge(message, req.body);
  exec('/home/victor/pollution_api/log.sh log_message');
  await Message.create({ text: JSON.stringify(message), user_sent: req.identity.user });
  return res.json({ Status: 'Ok' });
});

async function start() {
  await sequelize.authenticate();
  await sequelize.sync();
  app.listen(3000, '127.0.0.1', () => console.log('Listen on http://localhost:3000'));
}
start().catch((error) => {
  console.error('Collect API startup failed:', error.message);
  process.exit(1);
});
