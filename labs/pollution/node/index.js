'use strict';

const express = require('express');
const bodyParser = require('body-parser');
const sequelize = require('./db');

const app = express();
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: false }));

app.get('/', (_req, res) => {
  res.json({ Status: 'Ok', Message: 'Read documentation from api in /documentation' });
});
app.get('/health', (_req, res) => res.type('text').send('ok'));
app.use('/documentation', require('./routes/documentation'));
app.use('/auth', require('./routes/auth'));
app.use('/client', require('./routes/client'));
app.use('/admin', require('./routes/admin'));

async function start() {
  await sequelize.authenticate();
  await sequelize.sync();
  app.listen(3000, '127.0.0.1', () => console.log('Listen on http://localhost:3000'));
}
start().catch((error) => {
  console.error('Collect API startup failed:', error.message);
  process.exit(1);
});
