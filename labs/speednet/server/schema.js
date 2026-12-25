import { parse, GraphQLError } from 'graphql';
import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';
import { createHash, randomInt, randomUUID, timingSafeEqual } from 'node:crypto';
import { addMail, getPublicUser, seedCustomerBusinessData } from './database.js';

const typeDefs = parse([
  'enum Plan { BASIC PREMIUM BUSINESS }',
  'enum PlanStatus { TRIAL ACTIVE INACTIVE }',
  'type User {',
  '  id: Int!',
  '  email: String!',
  '  firstName: String!',
  '  lastName: String!',
  '  address: String!',
  '  phoneNumber: String!',
  '  username: String!',
  '  dataUsage: Float!',
  '  nextBillingDate: String',
  '  plan: Plan!',
  '  planStatus: PlanStatus!',
  '  trialEndDate: String',
  '  twoFactorAuthEnabled: Boolean!',
  '}',
  'type AuthPayload { token: String!, user: User! }',
  'type Invoice { id: ID!, invoiceNumber: String!, date: String!, amount: Float!, status: String! }',
  'type UsageStats { period: String!, dataUsed: Float!, dataLimit: Float!, percentage: Float! }',
  'input ProfileInput {',
  '  firstName: String',
  '  lastName: String',
  '  address: String',
  '  phoneNumber: String',
  '  twoFactorAuthEnabled: Boolean',
  '}',
  'type Query {',
  '  userProfile(userId: Int!): User',
  '  currentInvoice: Invoice',
  '  invoiceHistory: [Invoice!]!',
  '  dataUsageStats: UsageStats',
  '}',
  'type Mutation {',
  '  register(email: String!, password: String!, firstName: String, lastName: String): AuthPayload!',
  '  login(email: String!, password: String!): AuthPayload',
  '  updateProfile(input: ProfileInput!): User!',
  '  forgotPassword(email: String!): String!',
  '  devForgotPassword(email: String!): String!',
  '  resetPassword(token: String!, newPassword: String!): String!',
  '  verifyTwoFactor(token: String!, otp: String!): AuthPayload',
  '  resendOTP: String!',
  '}'
].join('\n'));

function requireUser(context) {
  if (!context.user) {
    throw new GraphQLError('Not authenticated', { extensions: { code: 'UNAUTHENTICATED' } });
  }
  return context.user;
}

function signSession(user, secret) {
  return jwt.sign({ userId: Number(user.id) }, secret, { expiresIn: '1h' });
}

function authPayload(user, secret) {
  return { token: signSession(user, secret), user: getPublicUser(user) };
}

function otpHash(value) {
  return createHash('sha256').update(String(value)).digest('hex');
}

function createOtpSession(db, user) {
  const token = randomUUID();
  const otp = String(randomInt(0, 10000)).padStart(4, '0');
  const expiresAt = Date.now() + (5 * 60 * 1000);
  db.prepare(
    'INSERT INTO two_factor_sessions (token, user_id, otp_hash, expires_at, used_at, created_at) VALUES (?, ?, ?, ?, NULL, ?)'
  ).run(token, Number(user.id), otpHash(otp), expiresAt, new Date().toISOString());

  addMail(db, {
    to: user.email,
    subject: 'Your SpeedNet ISP authentication code',
    body: 'Your SpeedNet ISP authentication code is: ' + otp + '\nThis code will expire in 5 minutes. If you did not request this code, please change your password immediately.'
  });
  return { token, otp };
}

function createResetToken(db, user, context) {
  const token = randomUUID();
  const expiresAt = Date.now() + (60 * 60 * 1000);
  db.prepare(
    'INSERT INTO password_reset_tokens (token, user_id, expires_at, used_at, created_at) VALUES (?, ?, ?, NULL, ?)'
  ).run(token, Number(user.id), expiresAt, new Date().toISOString());

  const host = context.req?.headers?.host || 'localhost:8080';
  const protocol = context.req?.headers?.['x-forwarded-proto'] || 'http';
  addMail(db, {
    to: user.email,
    subject: 'SpeedNet ISP password reset',
    body: 'Reset your SpeedNet password: ' + protocol + '://' + host + '/reset-password?token=' + token
  });
  return token;
}

function invoiceView(row) {
  const date = new Date(row.invoice_date + 'T00:00:00.000Z');
  return {
    id: String(row.id),
    invoiceNumber: row.invoice_number,
    date: new Intl.DateTimeFormat('en-US', {
      month: 'long',
      day: 'numeric',
      year: 'numeric',
      timeZone: 'UTC'
    }).format(date),
    amount: Number(row.amount),
    status: row.status
  };
}

function findInvoices(db, userId) {
  return db.prepare(
    'SELECT id, invoice_number, invoice_date, amount, status FROM invoices WHERE user_id = ? ORDER BY invoice_date DESC, id DESC'
  ).all(Number(userId)).map(invoiceView);
}

const resolvers = {
  User: {
    dataUsage: (user, _args, context) => {
      const row = context.db.prepare(
        'SELECT data_used FROM usage_records WHERE user_id = ?'
      ).get(Number(user.id));
      return row ? Number(row.data_used) : 0;
    }
  },
  Query: {
    userProfile: (_parent, args, context) => {
      requireUser(context);
      const row = context.db.prepare('SELECT * FROM users WHERE id = ?').get(Number(args.userId));
      return getPublicUser(row);
    },
    currentInvoice: (_parent, _args, context) => {
      const user = requireUser(context);
      const row = context.db.prepare(
        'SELECT id, invoice_number, invoice_date, amount, status FROM invoices WHERE user_id = ? ORDER BY invoice_date DESC, id DESC LIMIT 1'
      ).get(Number(user.id));
      return row ? invoiceView(row) : null;
    },
    invoiceHistory: (_parent, _args, context) => {
      const user = requireUser(context);
      return findInvoices(context.db, user.id);
    },
    dataUsageStats: (_parent, _args, context) => {
      const user = requireUser(context);
      const row = context.db.prepare(
        'SELECT period, data_used, data_limit FROM usage_records WHERE user_id = ?'
      ).get(Number(user.id));
      if (!row) return null;
      const limit = Number(row.data_limit);
      const used = Number(row.data_used);
      return {
        period: row.period,
        dataUsed: used,
        dataLimit: limit,
        percentage: limit > 0 ? Math.round((used / limit) * 1000) / 10 : 0
      };
    }
  },
  Mutation: {
    register: async (_parent, args, context) => {
      const email = String(args.email || '').trim().toLowerCase();
      const password = String(args.password || '');
      if (!email.includes('@') || email.length > 254) throw new GraphQLError('Invalid email address');
      if (password.length < 8 || password.length > 200) throw new GraphQLError('Password must be at least 8 characters');
      const firstName = String(args.firstName || '').trim().slice(0, 100);
      const lastName = String(args.lastName || '').trim().slice(0, 100);
      const passwordHash = await bcrypt.hash(password, 12);
      let result;
      try {
        result = context.db.prepare(
          'INSERT INTO users (email, password_hash, first_name, last_name, address, phone_number, username, plan, plan_status, next_billing_date, trial_end_date, two_factor_auth_enabled, role, created_at) ' +
          'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)'
        ).run(
          email,
          passwordHash,
          firstName,
          lastName,
          '',
          '',
          email.split('@')[0],
          'BASIC',
          'TRIAL',
          '2025-02-28',
          '2025-02-28',
          'customer',
          new Date().toISOString()
        );
      } catch (error) {
        if (String(error.message).includes('UNIQUE')) throw new GraphQLError('An account with this email already exists');
        throw error;
      }
      const user = context.db.prepare('SELECT * FROM users WHERE id = ?').get(Number(result.lastInsertRowid));
      seedCustomerBusinessData(context.db, user.id);
      addMail(context.db, {
        to: user.email,
        subject: 'Welcome to SpeedNet ISP',
        body: 'Welcome to SpeedNet ISP. Your account is ready to use.'
      });
      return authPayload(user, context.secret);
    },

    login: async (_parent, args, context) => {
      const email = String(args.email || '').trim().toLowerCase();
      const password = String(args.password || '');
      const user = context.db.prepare('SELECT * FROM users WHERE email = ? COLLATE NOCASE').get(email);
      if (!user || !(await bcrypt.compare(password, user.password_hash))) {
        throw new GraphQLError('Invalid credentials', { extensions: { code: 'UNAUTHENTICATED' } });
      }
      if (user.two_factor_auth_enabled) {
        const pending = createOtpSession(context.db, user);
        throw new GraphQLError('2FA_REQUIRED:' + pending.token, { extensions: { code: 'UNAUTHENTICATED' } });
      }
      return authPayload(user, context.secret);
    },

    updateProfile: (_parent, args, context) => {
      const user = requireUser(context);
      const input = args.input || {};
      const columns = {
        firstName: 'first_name',
        lastName: 'last_name',
        address: 'address',
        phoneNumber: 'phone_number',
        twoFactorAuthEnabled: 'two_factor_auth_enabled'
      };
      const updates = [];
      const values = [];
      for (const [field, column] of Object.entries(columns)) {
        if (!Object.prototype.hasOwnProperty.call(input, field) || input[field] === undefined) continue;
        const value = field === 'twoFactorAuthEnabled'
          ? (input[field] ? 1 : 0)
          : String(input[field] || '').trim().slice(0, 200);
        updates.push(column + ' = ?');
        values.push(value);
      }
      if (updates.length) {
        values.push(Number(user.id));
        context.db.prepare('UPDATE users SET ' + updates.join(', ') + ' WHERE id = ?').run(...values);
      }
      const updated = context.db.prepare('SELECT * FROM users WHERE id = ?').get(Number(user.id));
      return getPublicUser(updated);
    },

    forgotPassword: (_parent, args, context) => {
      const email = String(args.email || '').trim().toLowerCase();
      const user = context.db.prepare('SELECT * FROM users WHERE email = ? COLLATE NOCASE').get(email);
      if (!user) throw new GraphQLError('User not found');
      createResetToken(context.db, user, context);
      return 'Password reset instructions have been sent to your email';
    },

    devForgotPassword: (_parent, args, context) => {
      const email = String(args.email || '').trim().toLowerCase();
      const user = context.db.prepare('SELECT * FROM users WHERE email = ? COLLATE NOCASE').get(email);
      if (!user) throw new GraphQLError('User not found');
      const token = createResetToken(context.db, user, context);
      return 'Dev only! Password reset token: ' + token;
    },

    resetPassword: async (_parent, args, context) => {
      const token = String(args.token || '');
      const password = String(args.newPassword || '');
      if (password.length < 8 || password.length > 200) throw new GraphQLError('Password must be at least 8 characters');
      const reset = context.db.prepare(
        'SELECT token, user_id, expires_at, used_at FROM password_reset_tokens WHERE token = ?'
      ).get(token);
      if (!reset || reset.used_at || Number(reset.expires_at) < Date.now()) {
        throw new GraphQLError('Password reset token is invalid or expired');
      }
      const passwordHash = await bcrypt.hash(password, 12);
      const transaction = context.db.transaction(() => {
        context.db.prepare('UPDATE users SET password_hash = ? WHERE id = ?').run(passwordHash, Number(reset.user_id));
        context.db.prepare('UPDATE password_reset_tokens SET used_at = ? WHERE token = ?').run(Date.now(), token);
      });
      transaction();
      return 'Password has been reset successfully';
    },

    verifyTwoFactor: (_parent, args, context) => {
      const token = String(args.token || '');
      const otp = String(args.otp || '');
      const pending = context.db.prepare(
        'SELECT token, user_id, otp_hash, expires_at, used_at FROM two_factor_sessions WHERE token = ?'
      ).get(token);
      if (!pending || pending.used_at || Number(pending.expires_at) < Date.now()) {
        throw new GraphQLError('Two-factor session is invalid or expired');
      }
      const expected = Buffer.from(pending.otp_hash, 'hex');
      const supplied = Buffer.from(otpHash(otp), 'hex');
      if (expected.length !== supplied.length || !timingSafeEqual(expected, supplied)) {
        throw new GraphQLError('Verification failed: Invalid or expired OTP.');
      }
      context.db.prepare('UPDATE two_factor_sessions SET used_at = ? WHERE token = ?').run(Date.now(), token);
      const user = context.db.prepare('SELECT * FROM users WHERE id = ?').get(Number(pending.user_id));
      if (!user) throw new GraphQLError('Account no longer exists');
      return authPayload(user, context.secret);
    },

    resendOTP: (_parent, _args, context) => {
      const user = requireUser(context);
      if (!user.twoFactorAuthEnabled) throw new GraphQLError('Two-factor authentication is not enabled');
      createOtpSession(context.db, context.db.prepare('SELECT * FROM users WHERE id = ?').get(Number(user.id)));
      return 'A new authentication code has been sent to your email';
    }
  }
};

export { typeDefs, resolvers };
