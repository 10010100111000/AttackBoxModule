<?php
header('Content-Type: text/plain; charset=utf-8');
try {
    require_once __DIR__ . '/vendor/autoload.php';
    $client = new MongoDB\Client('mongodb://127.0.0.1:27017');
    $client->selectDatabase('admin')->command(['ping' => 1])->toArray();
    echo "ok";
} catch (Throwable $e) {
    http_response_code(503);
    echo "unavailable";
}
