'use strict';

const fs = require('fs');
const path = require('path');
const express = require('express');
const Busboy = require('busboy');
const db = require('../db');

const router = express.Router();
const PUBLIC_DIR = '/opt/blackout/public';
const UPLOAD_DIR = process.env.UPLOAD_DIR || '/var/lib/blackout-ops/uploads';
const FLAG_PATH = process.env.FLAG_PATH || '/flag.txt';

function requireAuth(req, res, next) {
  if (!req.session || !req.session.user) return res.redirect('/');
  next();
}

function requireVerified(req, res, next) {
  if (!req.session.user.verified) return res.redirect('/verify');
  next();
}

function requireAdmin(req, res, next) {
  if (!req.session || !req.session.user || req.session.user.role !== 'admin') {
    return res.redirect(req.session && req.session.user ? '/dashboard' : '/');
  }
  next();
}

router.get('/', (req, res) => {
  if (req.session && req.session.user) return res.redirect('/dashboard');
  res.sendFile(path.join(PUBLIC_DIR, 'login.html'));
});

router.get('/register', (_req, res) => {
  res.sendFile(path.join(PUBLIC_DIR, 'register.html'));
});

router.get('/dashboard', requireAuth, requireVerified, (_req, res) => {
  res.sendFile(path.join(PUBLIC_DIR, 'dashboard.html'));
});

router.get('/verify', requireAuth, (_req, res) => {
  res.sendFile(path.join(PUBLIC_DIR, 'verify.html'));
});

router.get('/evidence', requireAuth, requireVerified, (_req, res) => {
  res.sendFile(path.join(PUBLIC_DIR, 'evidence.html'));
});

router.get('/admin', requireAdmin, (_req, res) => {
  const flag = fs.readFileSync(FLAG_PATH, 'utf8').trim();
  res.render('admin.html', { flag });
});

router.post('/logout', (req, res) => {
  req.session.destroy(() => {
    res.clearCookie('connect.sid', { path: '/' });
    res.redirect('/');
  });
});

router.post('/upload', requireAuth, requireVerified, (req, res) => {
  const bb = new Busboy({ headers: req.headers });
  const writes = [];
  let fileCount = 0;
  let parserFailed = false;

  bb.on('file', (fieldName, file, filename) => {
    if (typeof filename !== 'string' || filename.length === 0) {
      file.resume();
      return;
    }

    fileCount += 1;
    const saveTo = path.join(UPLOAD_DIR, filename);
    const output = fs.createWriteStream(saveTo);
    let fileSize = 0;

    file.on('data', (data) => {
      fileSize += data.length;
    });

    writes.push(new Promise((resolve, reject) => {
      output.on('finish', async () => {
        try {
          await db.run(
            'INSERT INTO uploads(filename,size,uploadDate,uploadedBy) VALUES(?,?,?,?)',
            [filename, fileSize, new Date().toISOString(), req.session.user.id]
          );
          resolve();
        } catch (error) {
          reject(error);
        }
      });
      output.on('error', reject);
      file.on('error', reject);
    }));

    file.pipe(output);
  });

  bb.on('error', (error) => {
    parserFailed = true;
    console.error('[blackout-ops] multipart parser error:', error.message);
    if (!res.headersSent) res.status(400).type('text/plain').send('Malformed multipart request');
  });

  bb.on('finish', async () => {
    try {
      if (parserFailed) return;
      if (fileCount === 0) {
        if (!res.headersSent) res.status(400).type('text/plain').send('One evidence file is required');
        return;
      }

      await Promise.all(writes);
      if (!res.headersSent) res.status(200).type('text/plain').send('Upload complete');
    } catch (error) {
      console.error('[blackout-ops] upload failed:', error.message);
      if (!res.headersSent) res.status(500).type('text/plain').send('Upload could not be saved');
    }
  });

  req.pipe(bb);
});

router.use('/files', express.static(UPLOAD_DIR, {
  fallthrough: true,
  index: false,
  dotfiles: 'deny'
}));

module.exports = router;
