const fs = require('fs');
const bcrypt = require('bcryptjs');
const { MongoClient } = require('mongodb');

const mongoUrl = process.env.OVERGRAPH_MONGO_URL || 'mongodb://127.0.0.1:27017/overgraph';
const adminToken = fs.readFileSync(process.env.OVERGRAPH_ADMIN_TOKEN_FILE || '/var/lib/overgraph/admin-token', 'utf8').trim();
const adminPassword = fs.readFileSync(process.env.OVERGRAPH_ADMIN_PASSWORD_FILE || '/var/lib/overgraph/admin-password', 'utf8').trim();
const accountFlag = fs.readFileSync(process.env.OVERGRAPH_ACCOUNT_FLAG_FILE || '/opt/overgraph/seeds/account.txt', 'utf8').trim();

async function main() {
  if (!/^TTP\{[a-z2-7]{16}\}$/.test(accountFlag)) {
    throw new Error('Account release Flag is missing or malformed');
  }
  if (!/^[a-f0-9]{48}$/.test(adminToken) || adminPassword.length < 24) {
    throw new Error('Per-instance administrator credentials are invalid');
  }

  const client = new MongoClient(mongoUrl, { serverSelectionTimeoutMS: 5000 });
  await client.connect();
  try {
    const db = client.db('overgraph');
    const users = db.collection('users');
    const tasks = db.collection('tasks');
    const messages = db.collection('messages');
    const otpCodes = db.collection('otp_codes');
    const verifiedEmails = db.collection('verified_emails');
    const notices = db.collection('notices');
    const uploads = db.collection('uploads');

    await users.createIndex({ username: 1 }, { unique: true });
    await users.createIndex({ email: 1 }, { unique: true });
    await tasks.createIndex({ assignedTo: 1 });
    await messages.createIndex({ toUserId: 1, createdAt: -1 });
    await otpCodes.createIndex({ expiresAt: 1 }, { expireAfterSeconds: 0 });
    await otpCodes.createIndex({ email: 1 });
    await verifiedEmails.createIndex({ email: 1 }, { unique: true });
    await notices.createIndex({ createdAt: -1 });
    await uploads.createIndex({ createdAt: -1 });

    const passwordHash = await bcrypt.hash(adminPassword, 12);
    let admin = await users.findOne({ username: 'larry' });
    if (!admin) {
      const inserted = await users.insertOne({
        username: 'larry',
        email: 'larry@graph.trytopwn.test',
        passwordHash,
        admin: true,
        adminToken,
        firstname: 'Larry',
        lastname: 'Miller',
        createdAt: new Date()
      });
      admin = await users.findOne({ _id: inserted.insertedId });
    } else {
      await users.updateOne({ _id: admin._id }, {
        $set: {
          email: 'larry@graph.trytopwn.test',
          passwordHash,
          admin: true,
          adminToken
        }
      });
      admin = await users.findOne({ _id: admin._id });
    }

    const taskSeed = [
      {
        title: 'Review the quarterly graph-service roadmap',
        description: 'Check the service ownership and confirm the next review date.',
        dueDate: '2026-12-15'
      },
      {
        title: 'Approve the media processing backlog',
        description: 'Review outstanding video conversion requests.',
        dueDate: '2026-12-19'
      }
    ];
    for (const task of taskSeed) {
      await tasks.updateOne(
        { title: task.title, assignedTo: admin._id },
        { $setOnInsert: { ...task, assignedTo: admin._id, createdAt: new Date() } },
        { upsert: true }
      );
    }

    await db.collection('service_metadata').updateOne(
      { key: 'portal' },
      { $setOnInsert: { key: 'portal', name: 'OneGraph Portal', version: '1.0.0' } },
      { upsert: true }
    );

    console.log('OverGraph MongoDB seed complete');
  } finally {
    await client.close();
  }
}

main().catch((error) => {
  console.error('OverGraph seed failed:', error.message);
  process.exit(1);
});
