'use strict';

const crypto = require('crypto');
const db = require('../db');
const { visitReport } = require('../bot');

function publicUser(row) {
  if (!row) return null;
  return {
    id: String(row.id),
    email: row.email,
    role: row.role,
    inviteCode: row.inviteCode,
    verified: Boolean(row.verified)
  };
}

async function currentUser(context) {
  const id = context.req.session && context.req.session.user
    ? context.req.session.user.id
    : null;
  if (!id) return null;
  return db.get(
    'SELECT id,email,password,role,inviteCode,verified FROM users WHERE id=?',
    [id]
  );
}

async function requireUser(context, mustBeVerified = true) {
  const user = await currentUser(context);
  if (!user) throw new Error('Authentication required');
  if (mustBeVerified && !user.verified) {
    throw new Error('Account not verified. Please verify your account before performing this action.');
  }
  return user;
}

async function requireAdmin(context) {
  const user = await requireUser(context, true);
  if (user.role !== 'admin') throw new Error('Administrator access required');
  return user;
}

module.exports = {
  Query: {
    user: async (_parent, { email }) => {
      const row = await db.get(
        'SELECT id,email,role,inviteCode,verified FROM users WHERE email=?',
        [String(email).trim().toLowerCase()]
      );
      return publicUser(row);
    },

    me: async (_parent, _args, context) => {
      return publicUser(await currentUser(context));
    },

    incidentReports: async (_parent, _args, context) => {
      await requireAdmin(context);
      return db.all(
        'SELECT id,title,details,evidenceUrl,submittedAt,status FROM incident_reports ORDER BY id DESC'
      );
    },

    uploads: async (_parent, _args, context) => {
      const user = await requireUser(context, true);
      return db.all(
        'SELECT filename,mimeType,createdAt FROM uploads WHERE userId=? ORDER BY id DESC',
        [user.id]
      );
    }
  },

  Mutation: {
    register: async (_parent, { email, password }) => {
      const normalized = String(email).trim().toLowerCase();
      if (!normalized.endsWith('@blackout.ttp')) {
        throw new Error('Registration requires a @blackout.ttp address');
      }
      if (String(password).length < 8) {
        throw new Error('Access code must contain at least 8 characters');
      }

      const inviteCode = crypto.randomBytes(4).toString('hex').toUpperCase();
      const createdAt = new Date().toISOString();
      const result = await db.run(
        'INSERT INTO users(email,password,role,inviteCode,verified,createdAt) VALUES(?,?,?,?,?,?)',
        [normalized, String(password), 'user', inviteCode, 0, createdAt]
      );
      return publicUser(await db.get(
        'SELECT id,email,role,inviteCode,verified FROM users WHERE id=?',
        [result.lastID]
      ));
    },

    login: async (_parent, { email, password }, context) => {
      const user = await db.get(
        'SELECT id,email,password,role,inviteCode,verified FROM users WHERE email=?',
        [String(email).trim().toLowerCase()]
      );
      if (!user || user.password !== String(password)) {
        throw new Error('Invalid email or access code');
      }
      context.req.session.user = {
        id: user.id,
        email: user.email,
        role: user.role,
        verified: Boolean(user.verified)
      };
      return publicUser(user);
    },

    verifyAccount: async (_parent, { inviteCode }, context) => {
      const user = await requireUser(context, false);
      if (user.verified) return publicUser(user);
      if (String(inviteCode) !== user.inviteCode) {
        throw new Error('Invalid verification code');
      }
      await db.run('UPDATE users SET verified=1 WHERE id=?', [user.id]);
      context.req.session.user.verified = true;
      return publicUser(await db.get(
        'SELECT id,email,role,inviteCode,verified FROM users WHERE id=?',
        [user.id]
      ));
    },

    submitIncidentReport: async (_parent, { title, details, evidenceUrl }, context) => {
      const user = await requireUser(context, true);
      let target = null;

      if (evidenceUrl) {
        try {
          target = new URL(String(evidenceUrl));
        } catch (_error) {
          throw new Error('Evidence URL must be an absolute HTTP or HTTPS URL');
        }
        if (target.protocol !== 'http:' && target.protocol !== 'https:') {
          throw new Error('Evidence URL must use HTTP or HTTPS');
        }
      }

      const submittedAt = new Date().toISOString();
      const result = await db.run(
        'INSERT INTO incident_reports(userId,title,details,evidenceUrl,submittedAt,status) VALUES(?,?,?,?,?,?)',
        [user.id, String(title), String(details), evidenceUrl ? String(evidenceUrl) : null, submittedAt, 'PENDING']
      );
      const report = await db.get(
        'SELECT id,title,details,evidenceUrl,submittedAt,status FROM incident_reports WHERE id=?',
        [result.lastID]
      );

      if (target) {
        const admin = await db.get(
          "SELECT email,password FROM users WHERE role='admin' LIMIT 1"
        );
        if (admin) {
          setImmediate(() => {
            visitReport(String(evidenceUrl), admin.email, admin.password)
              .catch((error) => console.error('[blackout-ops] administrator review failed:', error.message));
          });
        }
      }
      return report;
    },

    updateIncidentReportStatus: async (_parent, { id, status }, context) => {
      await requireAdmin(context);
      const allowed = ['PENDING', 'INVESTIGATING', 'APPROVED', 'REJECTED', 'PENDING_INFO'];
      const nextStatus = String(status).toUpperCase();
      if (!allowed.includes(nextStatus)) throw new Error('Invalid incident status');
      await db.run(
        'UPDATE incident_reports SET status=? WHERE id=?',
        [nextStatus, Number(id)]
      );
      return db.get(
        'SELECT id,title,details,evidenceUrl,submittedAt,status FROM incident_reports WHERE id=?',
        [Number(id)]
      );
    }
  }
};
