<?php
$path = $_GET['path'] ?? 'default.png';
$path = urldecode($path);
$base = realpath(__DIR__ . '/../images');
$target = realpath(__DIR__ . '/../images/' . $path);
if ($target === false) { $target = __DIR__ . '/../images/' . $path; }
if (strpos($target, $base) !== 0) { http_response_code(404); exit; }
if (is_file($target)) {
  header('Content-Type: ' . (function_exists('mime_content_type') ? mime_content_type($target) : 'application/octet-stream'));
  readfile($target);
}
