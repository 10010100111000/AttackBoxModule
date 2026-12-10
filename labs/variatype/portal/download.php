<?php
require_once __DIR__ . '/auth.php';
require_login();
$file = $_GET['f'] ?? '';
$file = str_replace('../', '', $file);
$filepath = __DIR__ . '/files/' . $file;
if (!is_file($filepath)) {
    http_response_code(404);
    exit('File not found');
}
header('Content-Type: application/octet-stream');
header('Content-Disposition: attachment; filename="' . basename($filepath) . '"');
readfile($filepath);
?>