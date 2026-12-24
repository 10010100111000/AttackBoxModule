'use strict';
const http = require('http');
const fs = require('fs');
const puppeteer = require('puppeteer');

function check(port) {
  return new Promise((resolve) => {
    const request = http.get({ host: '127.0.0.1', port, path: '/healthz', timeout: 2500 }, (response) => {
      let body = '';
      response.setEncoding('utf8');
      response.on('data', (chunk) => { body += chunk; });
      response.on('end', () => {
        try {
          const data = JSON.parse(body);
          resolve(response.statusCode === 200 && data.status === 'ok' && data.database === 'ok');
        } catch (_error) {
          resolve(false);
        }
      });
    });
    request.on('timeout', () => request.destroy());
    request.on('error', () => resolve(false));
  });
}

(async () => {
  if (!fs.existsSync(puppeteer.executablePath())) throw new Error('Puppeteer browser missing');
  const results = await Promise.all([check(3000), check(1337)]);
  if (!results.every(Boolean)) throw new Error('Node/OpenResty health failed');
})().catch((error) => {
  console.error(error.message);
  process.exit(1);
});
