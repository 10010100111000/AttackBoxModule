<?php
declare(strict_types=1);
require_once __DIR__ . '/../src/bootstrap.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    if (current_user() === null) {
        header('Location: /login');
        exit;
    }
    http_response_code(405);
    exit('Method not allowed');
}
if (!csrf_valid()) {
    http_response_code(405);
    exit('Method not allowed');
}

$_SESSION = [];
if (ini_get('session.use_cookies')) {
    $params = session_get_cookie_params();
    setcookie(session_name(), '', time() - 42000, $params['path'], $params['domain'], $params['secure'], $params['httponly']);
}
session_destroy();
header('Location: /login');
exit;
