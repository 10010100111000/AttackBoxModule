<?php
require_once __DIR__ . '/../bootstrap.php';
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'POST') {
    http_response_code(405);
    exit('Method not allowed');
}
csrf_check();
$username = trim($_POST['username'] ?? '');
$password = (string)($_POST['pass'] ?? '');
if (!preg_match('/^[A-Za-z0-9_-]{3,32}$/', $username) || strlen($password) < 8 || strlen($password) > 72) {
    http_response_code(422);
    exit('Invalid account details.');
}
try {
    $stmt = ftp_db()->prepare('INSERT INTO accounts (username, pass, active) VALUES (?, ?, 1)');
    $stmt->execute([$username, md5($password)]);
} catch (PDOException $exception) {
    http_response_code(409);
    exit('That username is already in use.');
}
header('Location: /accounts?created=1', true, 303);
