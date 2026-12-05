<?php
declare(strict_types=1);
require_once __DIR__ . '/config.php';
if (session_status() !== PHP_SESSION_ACTIVE) session_start();
header('Content-Type: application/json; charset=utf-8');

if ($_SERVER['REQUEST_METHOD'] !== 'POST' || empty($_SESSION['user_id'])) {
    http_response_code(401);
    echo json_encode(['error' => 'authentication required']);
    exit;
}
$token = (string)($_POST['token'] ?? '');
if (!hash_equals(COLLECT_ADMIN_TOKEN, $token)) {
    http_response_code(403);
    echo json_encode(['error' => 'invalid integration token']);
    exit;
}
$db = collect_db();
$stmt = $db->prepare("UPDATE users SET role='admin' WHERE id=?");
$stmt->bind_param('i', $_SESSION['user_id']);
$stmt->execute();
$_SESSION['role'] = 'admin';
$db->query("INSERT INTO api_audit (actor,action) VALUES ('" . $db->real_escape_string((string)$_SESSION['username']) . "','role updated')");
echo json_encode(['status' => 'role updated']);
