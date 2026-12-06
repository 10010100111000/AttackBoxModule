<?php
require __DIR__ . '/bootstrap.php';
try {
    db()->query('SELECT 1');
    checkout_db()->query('SELECT 1');
    header('Content-Type: text/plain; charset=utf-8');
    echo "ok\n";
} catch (Throwable $error) {
    http_response_code(503);
    header('Content-Type: text/plain; charset=utf-8');
    echo "database unavailable\n";
}
