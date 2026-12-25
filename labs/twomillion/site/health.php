<?php
$config = parse_ini_file(__DIR__ . '/.env', false, INI_SCANNER_RAW);
try {
    $db = new mysqli(
        $config['DB_HOST'],
        $config['DB_USERNAME'],
        $config['DB_PASSWORD'],
        $config['DB_DATABASE']
    );
    if ($db->connect_errno) {
        throw new RuntimeException('database unavailable');
    }
    $db->close();
    header('Content-Type: text/plain; charset=utf-8');
    echo 'ok';
} catch (Throwable $error) {
    http_response_code(503);
    header('Content-Type: text/plain; charset=utf-8');
    echo 'unavailable';
}
