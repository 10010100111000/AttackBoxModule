const fs = require('fs');
const path = require('path');
const { MongoClient, ObjectId } = require('mongodb');

const MONGO_URL = process.env.MONGO_URL || 'mongodb://127.0.0.1:27017/shoppy';
const DB_NAME = process.env.MONGO_DB || 'shoppy';
const MANIFEST_FILE = process.env.MANIFEST_FILE || '/opt/shoppy/flags/manifest.json';
const RELEASE_DIR = process.env.RELEASE_DIR || '/opt/shoppy/flags/releases';

function readWebFlag() {
  const manifest = JSON.parse(fs.readFileSync(MANIFEST_FILE, 'utf8'));
  if (manifest.lab !== 'shoppy' || !manifest.version) {
    throw new Error('Invalid Shoppy Flag manifest identity or version');
  }

  const releaseFile = path.join(RELEASE_DIR, manifest.version + '.json');
  const release = JSON.parse(fs.readFileSync(releaseFile, 'utf8'));
  if (JSON.stringify(manifest) !== JSON.stringify(release)) {
    throw new Error('Current Flag manifest does not match its versioned release');
  }

  if (!Array.isArray(manifest.flags) || manifest.flags.length !== 1 || manifest.flags[0].id !== 'web') {
    throw new Error('Shoppy must define exactly one Web Flag');
  }

  const value = manifest.flags[0].value;
  if (typeof value !== 'string' || !/^TTP\{[^}]+\}$/.test(value)) {
    throw new Error('Invalid Shoppy Web Flag value');
  }
  return value;
}

async function main() {
  // The versioned Manifest is the sole Flag source of truth.
  const webFlag = readWebFlag();
  const client = new MongoClient(MONGO_URL);
  await client.connect();
  const db = client.db(DB_NAME);

  // IDs and MD5 hashes match public Shoppy database exports.
  // notes is a TTP-only checkpoint field, not an original Shoppy field.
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
      notes: `Internal account review marker: ${webFlag}`,
    },
  ];

  for (const user of users) {
    const { _id, username, password, notes } = user;
    const setFields = { password };
    if (notes) setFields.notes = notes;
    const unsetFields = { role: '', email: '' };
    if (!notes) unsetFields.notes = '';

    await db.collection('users').updateOne(
      { username },
      { $set: setFields, $setOnInsert: { _id }, $unset: unsetFields },
      { upsert: true }
    );
  }

  const products = [
    { name: 'PC', price: 1145 },
    { name: 'Smartphone', price: 200 },
    { name: 'Backpack', price: 30 },
    { name: 'Jacket', price: 20 },
    { name: 'Ventilator', price: 2 },
    { name: 'Controller', price: 15 },
  ];

  for (const product of products) {
    await db.collection('products').updateOne(
      { name: product.name },
      { $set: { price: product.price }, $unset: { category: '', status: '', sku: '', featured: '', order: '' } },
      { upsert: true }
    );
  }

  await db.collection('users').createIndex({ username: 1 }, { unique: true });
  await db.collection('products').createIndex({ name: 1 }, { unique: true });
  console.log('Shoppy database seed completed successfully.');
  await client.close();
}

main().catch((err) => {
  console.error('Shoppy seed failed:', err);
  process.exit(1);
});
