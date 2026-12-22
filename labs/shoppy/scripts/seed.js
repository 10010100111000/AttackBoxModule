const crypto = require('crypto');
const fs = require('fs');
const { MongoClient, ObjectId } = require('mongodb');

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

  // These IDs and password hashes match the public Shoppy database evidence.
  const users = [
    {
      _id: new ObjectId('62db0e93d6d6a999a66ee67a'),
      username: 'admin',
      password: '23c6877d9e2b564ef8b32c3a23de27b2',
    },
    {
      _id: new ObjectId('62db0e93d6d6a999a66ee67b'),
      username: 'josh',
      password: '6ebcea65320589ca4f2f1ce039975995',
      // TTP-only teaching marker; it is not claimed to be an original Shoppy field.
      notes: `Internal account review marker: ${webFlag}`,
    },
  ];

  // The collections contain only fixed lab seed data. Replacing them on each
  // startup removes stale records from earlier image builds and is deterministic.
  await db.collection('users').deleteMany({});
  await db.collection('products').deleteMany({});
  await db.collection('users').insertMany(users);

  // These six product rows and prices match the original Shoppy admin screenshot.
  const products = [
    { name: 'PC', price: 1145 },
    { name: 'Smartphone', price: 200 },
    { name: 'Backpack', price: 30 },
    { name: 'Jacket', price: 20 },
    { name: 'Ventilator', price: 2 },
    { name: 'Controller', price: 15 },
  ];
  await db.collection('products').insertMany(products);

  await db.collection('users').createIndex({ username: 1 }, { unique: true });
  await db.collection('products').createIndex({ name: 1 }, { unique: true });

  console.log('Shoppy database seed completed successfully.');
  await client.close();
}

main().catch((err) => {
  console.error('Shoppy seed failed:', err);
  process.exit(1);
});
