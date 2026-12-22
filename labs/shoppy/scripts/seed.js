const crypto = require('crypto');
const fs = require('fs');
const { MongoClient } = require('mongodb');

const MONGO_URL = process.env.MONGO_URL || 'mongodb://127.0.0.1:27017/shoppy';
const DB_NAME = process.env.MONGO_DB || 'shoppy';
const FLAG_FILE = process.env.FLAG_FILE || '/opt/shoppy/flags/web.txt';

function readWebFlag() {
  return fs.readFileSync(FLAG_FILE, 'utf8').trim();
}

function md5(value) {
  return crypto.createHash('md5').update(String(value)).digest('hex');
}

async function main() {
  const webFlag = readWebFlag();
  const client = new MongoClient(MONGO_URL);
  await client.connect();
  const db = client.db(DB_NAME);

  // Admin uses a non-dictionary-crackable password hash matching original Shoppy behavior.
  const adminPasswordHash = md5('Shoppy!Admin#2022$Kx9vQpLmWz74');
  const joshPasswordHash = md5('remembermethisway');

  const users = [
    {
      username: 'admin',
      password: adminPasswordHash,
      role: 'administrator',
      email: 'admin@shoppy.test',
      notes: 'Primary store administrator account',
    },
    {
      username: 'josh',
      password: joshPasswordHash,
      role: 'developer',
      email: 'josh@shoppy.test',
      notes: `Beta storefront developer. Internal audit marker: ${webFlag}`,
    },
  ];

  for (const user of users) {
    await db.collection('users').updateOne(
      { username: user.username },
      { $setOnInsert: user },
      { upsert: true }
    );
  }

  const products = [
    {
      sku: 'SHP-AUD-101',
      name: 'Studio Wireless Headphones',
      category: 'Audio',
      price: 149.0,
      status: 'Pre-launch',
      featured: true,
      order: 1,
    },
    {
      sku: 'SHP-KEY-204',
      name: 'Tactile Mechanical Keyboard 75%',
      category: 'Peripherals',
      price: 119.0,
      status: 'Pre-launch',
      featured: true,
      order: 2,
    },
    {
      sku: 'SHP-DSK-309',
      name: 'Minimalist Desk Task Lamp',
      category: 'Workspace',
      price: 68.0,
      status: 'Pre-launch',
      featured: true,
      order: 3,
    },
    {
      sku: 'SHP-KIT-412',
      name: 'Precision Pour-Over Kettle',
      category: 'Lifestyle',
      price: 84.0,
      status: 'Pre-launch',
      featured: true,
      order: 4,
    },
  ];

  for (const product of products) {
    await db.collection('products').updateOne(
      { sku: product.sku },
      { $setOnInsert: product },
      { upsert: true }
    );
  }

  const subscribers = [
    { email: 'earlybird@shoppy.test', createdAt: new Date('2022-09-01T10:00:00Z') },
    { email: 'preview@shoppy.test', createdAt: new Date('2022-09-05T14:30:00Z') },
  ];

  for (const sub of subscribers) {
    await db.collection('subscribers').updateOne(
      { email: sub.email },
      { $setOnInsert: sub },
      { upsert: true }
    );
  }

  await db.collection('users').createIndex({ username: 1 }, { unique: true });
  await db.collection('products').createIndex({ sku: 1 }, { unique: true });
  await db.collection('subscribers').createIndex({ email: 1 }, { unique: true });

  console.log('Shoppy database seed completed successfully.');
  await client.close();
}

main().catch((err) => {
  console.error('Shoppy seed failed:', err);
  process.exit(1);
});
