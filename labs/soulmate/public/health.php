<?php
declare(strict_types=1);
require_once __DIR__ . '/../src/bootstrap.php';
try {
    db()->query('SELECT 1')->fetchColumn();
    header('Content-Type: text/plain; charset=utf-8');
    echo "ok\n";
} catch (Throwable $exception) {
    http_response_code(503);
    header('Content-Type: text/plain; charset=utf-8');
    echo "unavailable\n";
}
