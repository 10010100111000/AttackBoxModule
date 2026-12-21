const { MongoClient } = require('mongodb');

const MONGO_URI = process.env.MONGO_URI || 'mongodb://127.0.0.1:27017';

async function seed() {
  const client = new MongoClient(MONGO_URI);
  await client.connect();
  const db = client.db('mailroom');

  const users = db.collection('users');
  await users.updateOne(
    { email: 'tristan@mailroom.htb' },
    {
      $setOnInsert: {
        username: 'tristan',
        email: 'tristan@mailroom.htb',
        password: 'TristanMail2023!Secure',
        role: 'admin'
      }
    },
    { upsert: true }
  );
  await users.updateOne(
    { email: 'matthew@mailroom.htb' },
    {
      $setOnInsert: {
        username: 'matthew',
        email: 'matthew@mailroom.htb',
        password: 'MatthewRelay#9941',
        role: 'staff'
      }
    },
    { upsert: true }
  );
  await users.updateOne(
    { email: 'elena@mailroom.htb' },
    {
      $setOnInsert: {
        username: 'elena',
        email: 'elena@mailroom.htb',
        password: 'ElenaOps!2023',
        role: 'staff'
      }
    },
    { upsert: true }
  );

  const inquiries = db.collection('inquiries');
  const count = await inquiries.countDocuments();
  if (count === 0) {
    await inquiries.insertMany([
      {
        name: 'Alice Vance',
        email: 'alice@partner-corp.example',
        message: 'Checking SPF record propagation for our relay domain.',
        reviewed: true,
        createdAt: new Date('2023-04-10T09:00:00Z')
      },
      {
        name: 'Bob Mercer',
        email: 'bob@northstar.example',
        message: 'Requesting DKIM key rotation schedule for Q2.',
        reviewed: true,
        createdAt: new Date('2023-04-12T14:30:00Z')
      }
    ]);
  }

  console.log('Mailroom seed completed.');
  await client.close();
}

seed().catch((err) => {
  console.error('Seed failed:', err);
  process.exit(1);
});
