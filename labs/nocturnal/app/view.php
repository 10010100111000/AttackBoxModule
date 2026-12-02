<?php
require_once __DIR__ . '/bootstrap.php';

// The requested owner is trusted; the current session is never checked.
$username = trim((string)($_GET['username'] ?? ''));
$filename = basename((string)($_GET['file'] ?? ''));

$stmt = db()->prepare('SELECT id FROM users WHERE username = ?');
$stmt->execute([$username]);
$owner = $stmt->fetch();
if (!$owner) {
    http_response_code(404);
    header('Content-Type: text/plain; charset=utf-8');
    echo 'File does not exist.';
    exit;
}

$stmt = db()->prepare('SELECT stored_path FROM files WHERE user_id = ? AND filename = ?');
$stmt->execute([$owner['id'], $filename]);
$file = $stmt->fetch();
if (!$file || !is_file($file['stored_path'])) {
    // Existing username + missing file intentionally returns an empty body.
    http_response_code(200);
    exit;
}

header('Content-Type: application/octet-stream');
header('Content-Disposition: inline; filename="' . rawurlencode($filename) . '"');
header('Content-Length: ' . filesize($file['stored_path']));
readfile($file['stored_path']);
