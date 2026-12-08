const http = require('http');
const fs = require('fs');
const { MongoClient } = require('mongodb');

async function checkMongo() {
  const client = new MongoClient('mongodb://127.0.0.1:27017/overgraph', {
    serverSelectionTimeoutMS: 2500
  });
  try {
    await client.connect();
    await client.db().admin().ping();
  } finally {
    await client.close().catch(() => {});
  }
}

function checkHttp() {
  return new Promise((resolve, reject) => {
    const request = http.get({
      host: '127.0.0.1',
      port: 80,
      path: '/healthz',
      headers: { Host: 'internal-api.graph.trytopwn.test' },
      timeout: 4000
    }, (response) => {
      let body = '';
      response.on('data', chunk => { body += chunk.toString(); });
      response.on('end', () => {
        try {
          const status = JSON.parse(body);
          if (response.statusCode === 200 && status.web === 'ok' && status.mongodb === 'ok') {
            resolve();
          } else {
            reject(new Error('HTTP health response invalid'));
          }
        } catch (error) {
          reject(error);
        }
      });
    });
    request.on('timeout', () => request.destroy(new Error('HTTP health timeout')));
    request.on('error', reject);
  });
}

(async () => {
  await checkMongo();
  await checkHttp();
  if (!fs.existsSync('/run/overgraph/bot.ready')) {
    throw new Error('Administrator browser has not completed UI initialization');
  }
  process.exit(0);
})().catch(() => process.exit(1));
