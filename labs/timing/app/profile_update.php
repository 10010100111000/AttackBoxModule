<?php
declare(strict_types=1);
session_start();
require_once __DIR__ . '/db.php';

header('Content-Type: application/json; charset=utf-8');

if (!isset($_SESSION['user_id'])) {
    http_response_code(401);
    echo json_encode(['error' => 'Unauthorized']);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['error' => 'Method Not Allowed']);
    exit;
}

// Explicit allowlist of updatable fields; never trust role/id from request body.
$displayName = trim((string)($_POST['display_name'] ?? ''));
$email = trim((string)($_POST['email'] ?? ''));

if ($displayName === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    http_response_code(400);
    echo json_encode(['error' => 'Invalid input']);
    exit;
}

$stmt = get_db()->prepare('UPDATE users SET display_name = ?, email = ? WHERE id = ?');
$stmt->execute([$displayName, $email, (int)$_SESSION['user_id']]);

echo json_encode(['status' => 'updated', 'display_name' => $displayName, 'email' => $email]);
