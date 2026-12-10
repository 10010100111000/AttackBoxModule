<?php
session_start();
if (!isset($_SESSION['user'])) {
    header('Location: login.php');
    exit;
}
require_once __DIR__ . '/config.php';
if (!isset($_GET['file']) || !filter_var($_GET['file'], FILTER_VALIDATE_INT)) {
    http_response_code(404);
    exit;
}
$id = (int) $_GET['file'];
$log = sprintf("%d,%s,%d\n", time(), $_SESSION['user'], $id);
file_put_contents('/var/www/file_access.log', $log, FILE_APPEND | LOCK_EX);
$db = connectDB();
$stmt = $db->prepare('SELECT name, size, data FROM files WHERE id = ? LIMIT 1');
$stmt->bind_param('i', $id);
$stmt->execute();
$row = $stmt->get_result()->fetch_assoc();
if (!$row) {
    http_response_code(404);
    exit;
}
header('Content-Description: File Transfer');
header('Content-Type: application/octet-stream');
header('Content-Disposition: attachment; filename="' . basename($row['name']) . '"');
header('Content-Length: ' . (int)$row['size']);
echo $row['data'];
$stmt->close();
$db->close();
