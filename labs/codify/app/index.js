'use strict';

const express = require('express');
const path = require('path');
const util = require('util');
const { VM } = require('vm2');

const app = express();
const PORT = 3000;
const ALLOWED_MODULES = new Set([
  'url', 'crypto', 'util', 'events', 'assert', 'stream', 'path', 'os', 'zlib'
]);

app.use(express.json({ limit: '32kb', strict: true }));
app.use(express.static(path.join(__dirname, 'public'), {
  fallthrough: true,
  etag: true,
  maxAge: 0
}));

function restrictedRequire(name) {
  if (typeof name !== 'string' || !ALLOWED_MODULES.has(name)) {
    throw new Error('Module "' + String(name) + '" is not allowed.');
  }
  return require(name);
}

function printable(value) {
  if (typeof value === 'undefined') return '';
  if (typeof value === 'string') return value;
  try {
    return util.inspect(value, { depth: 3, maxArrayLength: 40, breakLength: 100 });
  } catch (_error) {
    return String(value);
  }
}

function page(name) {
  return path.join(__dirname, 'views', name + '.html');
}

app.get('/', (_req, res) => res.sendFile(page('home')));
app.get('/about', (_req, res) => res.sendFile(page('about')));
app.get('/limitations', (_req, res) => res.sendFile(page('limitations')));
app.get('/editor', (_req, res) => res.sendFile(page('editor')));
app.get('/examples', (_req, res) => res.sendFile(page('examples')));
app.get('/support', (_req, res) => res.sendFile(page('support')));

app.post('/run', (req, res) => {
  const code = req.body && req.body.code;
  if (typeof code !== 'string' || code.trim() === '') {
    return res.status(400).json({
      ok: false,
      stdout: '',
      error: 'Please enter JavaScript code before running it.'
    });
  }
  if (code.length > 24000) {
    return res.status(413).json({
      ok: false,
      stdout: '',
      error: 'The submitted program is too large.'
    });
  }

  const output = [];
  const sandboxConsole = Object.freeze({
    log: (...values) => output.push(values.map(printable).join(' ')),
    info: (...values) => output.push(values.map(printable).join(' ')),
    warn: (...values) => output.push(values.map(printable).join(' ')),
    error: (...values) => output.push(values.map(printable).join(' '))
  });

  try {
    const vm = new VM({
      timeout: 5000,
      sandbox: {
        require: restrictedRequire,
        console: sandboxConsole
      }
    });
    const result = vm.run(code, 'codify-editor.js');
    return res.json({
      ok: true,
      stdout: output.join('\n'),
      result: printable(result)
    });
  } catch (error) {
    return res.json({
      ok: false,
      stdout: output.join('\n'),
      error: error && error.message ? error.message : String(error)
    });
  }
});

app.use((_req, res) => {
  res.status(404).type('text').send('The requested Codify page was not found.');
});

app.listen(PORT, '0.0.0.0', () => {
  process.stdout.write('[codify] Express playground listening on 0.0.0.0:' + PORT + '\n');
});
