<?php
declare(strict_types=1);

$remoteAddress = $_SERVER['REMOTE_ADDR'] ?? '';
if (!in_array($remoteAddress, ['127.0.0.1', '::1'], true)) {
    http_response_code(403);
    exit('Local callback only.');
}

$data = isset($_GET['data']) && is_string($_GET['data']) ? $_GET['data'] : '';
$data = preg_replace('/[^A-Za-z0-9._-]/', '', $data);
if ($data !== '') {
    file_put_contents(sys_get_temp_dir() . '/web-injection-xxe-callback.log', $data . PHP_EOL, FILE_APPEND | LOCK_EX);
}

http_response_code(204);
