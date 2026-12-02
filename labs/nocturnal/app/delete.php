<?php
require_once __DIR__ . '/bootstrap.php';
$user = require_login();
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Allow: POST');
    http_response_code(405);
    exit('Method not allowed');
}
$sessionToken = (string)($_SESSION['file_csrf'] ?? '');
$submitted = (string)($_POST['token'] ?? '');
if ($sessionToken === '' || !hash_equals($sessionToken, $submitted)) {
    http_response_code(403);
    exit('Invalid document action.');
}
$id = filter_var($_POST['id'] ?? null, FILTER_VALIDATE_INT, ['options'=>['min_range'=>1]]);
if ($id === false || $id === null) {
    http_response_code(400);
    exit('Invalid document identifier.');
}
$lookup = db()->prepare('SELECT filename, stored_path FROM files WHERE id = ? AND user_id = ?');
$lookup->execute([$id, $user['id']]);
$file = $lookup->fetch();
if (!$file) {
    http_response_code(404);
    exit('Document not found.');
}
// Only a user's own uploaded file path can be removed by this operation.
$root = nocturnal_env()['UPLOAD_ROOT'] ?? NOCTURNAL_ROOT . '/uploads';
$expected = $root . '/' . $user['username'] . '/' . basename($file['filename']);
if ($file['stored_path'] !== $expected || is_link($expected)) {
    http_response_code(403);
    exit('Invalid document path.');
}
if (is_file($expected) && !unlink($expected)) {
    http_response_code(503);
    exit('Unable to remove document.');
}
$delete = db()->prepare('DELETE FROM files WHERE id = ? AND user_id = ?');
$delete->execute([$id, $user['id']]);
header('Location: /upload.php?deleted=1', true, 303);
exit;
