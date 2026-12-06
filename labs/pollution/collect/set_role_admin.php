<?php
declare(strict_types=1);
require_once __DIR__ . '/config.php';
header('Content-Type: text/html; charset=utf-8');

if ($_SERVER['REQUEST_METHOD'] !== 'POST' || empty($_SESSION['user_id'])) {
    http_response_code(401);
    echo 'A signed-in Collect account is required.';
    exit;
}

$token = (string)($_POST['token'] ?? '');
if (!hash_equals(COLLECT_ADMIN_TOKEN, $token)) {
    http_response_code(403);
    echo 'The integration token was not accepted.';
    exit;
}

$db = collect_db();
$stmt = $db->prepare("UPDATE users SET role='admin' WHERE id=?");
$stmt->bind_param('i', $_SESSION['user_id']);
$stmt->execute();
$_SESSION['role'] = 'admin';
$audit = $db->prepare("INSERT INTO api_audit (actor,action) VALUES (?, 'role updated')");
$audit->bind_param('s', $_SESSION['username']);
$audit->execute();

header('Location: /admin', true, 302);
exit;
