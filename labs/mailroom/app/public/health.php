<?php
require_once '/opt/mailroom/app/bootstrap.php';
try {
    mailroom_db()->command(['ping' => 1]);
    header('Content-Type: application/json');
    echo json_encode(['status' => 'ok', 'service' => 'mailroom']);
} catch (Throwable $error) {
    http_response_code(503);
    header('Content-Type: application/json');
    echo json_encode(['status' => 'error']);
}
