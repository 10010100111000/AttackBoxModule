<?php
declare(strict_types=1);

require_once '/opt/mailroom/app/vendor/autoload.php';

$client = new MongoDB\Client('mongodb://127.0.0.1:27017');
$mailroom = $client->selectDatabase('mailroom');
$backend = $client->selectDatabase('backend_panel');

$mailroom->inquiries->createIndex(['reviewed' => 1, 'createdAt' => 1]);
$backend->users->createIndex(['email' => 1], ['unique' => true]);
$backend->tokens->createIndex(['token' => 1], ['unique' => true]);
$backend->tokens->createIndex(['createdAt' => 1], ['expireAfterSeconds' => 3600]);

$tristanPassword = getenv('MAILROOM_TRISTAN_PASSWORD');
if (!is_string($tristanPassword) || $tristanPassword === '') {
    throw new RuntimeException('MAILROOM_TRISTAN_PASSWORD is required for the initial staff seed');
}

$backend->users->updateOne(
    ['email' => 'tristan@mailroom.ttp'],
    ['$set' => [
        'username' => 'tristan',
        'email' => 'tristan@mailroom.ttp',
        'password' => $tristanPassword,
        'role' => 'admin'
    ]],
    ['upsert' => true]
);

if ($mailroom->inquiries->countDocuments() === 0) {
    $mailroom->inquiries->insertMany([
        [
            '_id' => 'welcome-001',
            'name' => 'Alice Vance',
            'email' => 'alice@partner.example',
            'title' => 'Relay configuration',
            'message' => 'Please confirm the collection window for our office parcels.',
            'reviewed' => true,
            'createdAt' => new MongoDB\BSON\UTCDateTime(strtotime('2023-04-10T09:00:00Z') * 1000)
        ],
        [
            '_id' => 'welcome-002',
            'name' => 'Bob Mercer',
            'email' => 'bob@northstar.example',
            'title' => 'DKIM rotation',
            'message' => 'Could you confirm the delivery status of the signed documents?',
            'reviewed' => true,
            'createdAt' => new MongoDB\BSON\UTCDateTime(strtotime('2023-04-12T14:30:00Z') * 1000)
        ]
    ]);
}

echo "Mailroom seed completed.\n";
