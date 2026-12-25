'use strict';

const express = require('express');
const session = require('express-session');
const nunjucks = require('nunjucks');
const cors = require('cors');
const bodyParser = require('body-parser');
const { ApolloServer } = require('@apollo/server');
const { expressMiddleware } = require('@apollo/server/express4');
const typeDefs = require('./graphql/schema');
const resolvers = require('./graphql/resolvers');
const pages = require('./routes/pages');
const db = require('./db');

const app = express();
const PORT = Number(process.env.PORT || 3000);

app.disable('x-powered-by');
app.set('view engine', 'html');
nunjucks.configure('/opt/blackout/views', {
  autoescape: true,
  express: app
});

app.use(session({
  secret: 'your-secret-key',
  resave: false,
  saveUninitialized: false,
  cookie: {
    httpOnly: true,
    sameSite: 'lax',
    secure: false,
    maxAge: 8 * 60 * 60 * 1000
  }
}));

app.use('/assets', express.static('/opt/blackout/public'));

app.get('/healthz', async (_req, res) => {
  try {
    await db.get('SELECT 1 AS ok');
    res.json({ status: 'ok', database: 'ok' });
  } catch (_error) {
    res.status(503).json({ status: 'degraded', database: 'unavailable' });
  }
});

async function start() {
  const server = new ApolloServer({ typeDefs, resolvers, introspection: true });
  await server.start();

  app.use(
    '/graphql',
    cors(),
    bodyParser.json({ limit: '1mb' }),
    expressMiddleware(server, {
      context: async ({ req, res }) => ({ req, res })
    })
  );

  app.use('/', pages);

  app.use((error, _req, res, _next) => {
    console.error('[blackout-ops] request error:', error.message);
    if (!res.headersSent) res.status(500).type('text/plain').send('Internal server error');
  });

  app.listen(PORT, '127.0.0.1', () => {
    console.log('Blackout Ops listening on 127.0.0.1:' + PORT);
  });
}

start().catch((error) => {
  console.error('[blackout-ops] startup failed:', error);
  process.exit(1);
});
